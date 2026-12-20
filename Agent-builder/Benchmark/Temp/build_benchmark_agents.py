#!/usr/bin/env python3
"""Build and freeze ten benchmark GIS agents using the existing Agent Builder.

Only the ten short agent-building requests are supplied. This runner never
opens benchmark questions, task packages, reference answers, or raw datasets.
Generated artifacts remain local under the ignored Benchmark/data/ directory.

Run from repository root:
  python 'Agent-builder/Benchmark/build_benchmark_agents.py' self-test
  python 'Agent-builder/Benchmark/build_benchmark_agents.py' plan
  python 'Agent-builder/Benchmark/build_benchmark_agents.py' run --limit 1
  python 'Agent-builder/Benchmark/build_benchmark_agents.py' run
  python 'Agent-builder/Benchmark/build_benchmark_agents.py' status
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILDER_DIR = HERE.parent / "Agent Builder"
BASE_DIR = HERE.parent / "Base agent"
BUILDER = BUILDER_DIR / "builder.py"
REQUEST_FILE = HERE / "agent_build_requests.txt"
DEFAULT_RUN = HERE / "data" / "agent_build_runs" / "batch_01"
SPECIALTIES = (
    "Cartography", "GIS Data Management", "Spatial Analysis", "Spatial Modeling",
    "Web GIS", "Urban Planning", "Hydrology", "Environmental Science",
    "Public Health", "Disaster Management",
)
LOCK_FILES = (
    BUILDER_DIR / "builder.py",
    BUILDER_DIR / "research.py",
    BUILDER_DIR / "policies.json",
    BUILDER_DIR / "INSTRUCTIONS.md",
    BUILDER_DIR / "requirements.txt",
    BASE_DIR / "general_agent.py",
    BASE_DIR / "agent_runtime.py",
    BASE_DIR / "keenable_search.py",
    REQUEST_FILE,
)


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return hash_bytes(path.read_bytes())


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")


def requests(path: Path = REQUEST_FILE) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    expected = [f"Build a GIS agent specializing in {s}." for s in SPECIALTIES]
    if lines != expected:
        raise ValueError("Requests must be exactly the ten approved one-sentence requests, in order.")
    return [{"specialty":s, "slug":slug(s), "request":line} for s,line in zip(SPECIALTIES, lines)]


def lock(max_steps: int) -> dict:
    missing = [str(p) for p in LOCK_FILES if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing builder dependencies: " + ", ".join(missing))
    base = (BASE_DIR / "general_agent.py").read_text(encoding="utf-8")
    match = re.search(r'^MODEL\s*=\s*[\"\']([^\"\']+)[\"\']', base, flags=re.M)
    return {
        "schema_version": 1,
        "model_declared_by_base_agent": match.group(1) if match else "unknown (inspect base agent)",
        "max_steps_per_build": max_steps,
        "request_file_sha256": sha(REQUEST_FILE),
        "builder_file_sha256": {str(p.relative_to(HERE.parent)):sha(p) for p in LOCK_FILES},
    }


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as tmp:
        temp_path = Path(tmp.name)
        json.dump(payload, tmp, indent=2, ensure_ascii=False)
        tmp.write("\n")
    temp_path.replace(path)


def assess_output(path: Path, request: str) -> dict:
    record_path = path / "decision_record.json"
    if not record_path.is_file():
        return {"valid": False, "reason": "decision_record.json is absent"}
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
        if record.get("request") != request:
            return {"valid": False, "reason": "request mismatch"}
        if (record.get("review") or {}).get("errors"):
            return {"valid": False, "reason": "construction review contains errors"}
        mode = record.get("mode")
        if mode == "skill":
            skill = path / "SKILL.md"
            if not skill.is_file() or sha(skill) != record.get("skill_sha256"):
                return {"valid": False, "reason": "missing or changed SKILL.md"}
        elif mode == "base_only":
            if (path / "SKILL.md").exists():
                return {"valid": False, "reason": "base_only build unexpectedly has SKILL.md"}
        else:
            return {"valid": False, "reason": f"unknown mode {mode!r}"}
        return {"valid": True, "mode": mode,
                "provisional": bool(record.get("provisional")),
                "decision_record_sha256": sha(record_path),
                "skill_sha256": record.get("skill_sha256")}
    except (ValueError, OSError, TypeError) as exc:
        return {"valid": False, "reason": f"unreadable record ({type(exc).__name__})"}


def read_existing(path: Path) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def initialize(root: Path, config: dict) -> dict:
    path = root / "build_manifest.json"
    previous = read_existing(path)
    if previous:
        if previous.get("build_lock") != config:
            raise ValueError("Builder source files, requests, or max-steps differ from the frozen run. "
                             "Use a new --run-dir to start a separate build batch.")
        return previous
    payload = {"created_utc": utcnow(), "build_lock": config, "agents": {},
               "warning": "Construction review is not benchmark evaluation. No task text was given to the builder."}
    atomic_json(path, payload)
    return payload


def show_status(root: Path, items: list[dict]) -> None:
    manifest = read_existing(root / "build_manifest.json")
    for item in items:
        p = root / "agents" / item["slug"]
        result = assess_output(p, item["request"])
        recorded = (manifest or {}).get("agents", {}).get(item["slug"], {})
        state = ("built:"+result["mode"]+(":provisional" if result["provisional"] else "")
                 if result["valid"] else recorded.get("status", "not_built"))
        if not result["valid"] and p.exists() and any(p.iterdir()):
            state += " (output not validated: " + result["reason"] + ")"
        print(f"{item['slug']:<24} {state}")


def execute(root: Path, items: list[dict], *, max_steps: int, timeout: int,
            only: str | None = None, limit: int | None = None,
            continue_on_error: bool = False) -> int:
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        print("OPENAI_API_KEY is missing. Configure it privately in Codespaces.", file=sys.stderr)
        return 2
    config = lock(max_steps)
    root = root.resolve()
    manifest = initialize(root, config)
    pending = [r for r in items if only is None or r["slug"] == only]
    completed = 0
    failed = 0
    for item in pending:
        out = root / "agents" / item["slug"]
        quality = assess_output(out, item["request"])
        if quality["valid"]:
            print(f"SKIP verified existing build: {item['specialty']}", flush=True)
            manifest["agents"][item["slug"]] = dict(status="built", request=item["request"], **quality)
            atomic_json(root / "build_manifest.json", manifest)
            continue
        if limit is not None and completed >= limit:
            break
        if out.exists() and any(out.iterdir()):
            print(f"STOP: {out} exists but is not a validated release ({quality['reason']}). "
                  "Use a NEW --run-dir to preserve this artifact and retry.", file=sys.stderr)
            return 2
        print(f"\nBUILD {item['specialty']}: {item['request']}", flush=True)
        manifest["agents"][item["slug"]] = {"status":"running", "request":item["request"],
                                             "started_utc":utcnow()}
        atomic_json(root / "build_manifest.json", manifest)
        cmd = [sys.executable, str(BUILDER), item["request"], "--output", str(out),
               "--workspace", str(root / "research" / item["slug"]),
               "--max-steps", str(max_steps)]
        result_code = 1
        error_kind = None
        try:
            result = subprocess.run(cmd, check=False, timeout=timeout)
            result_code = result.returncode
        except subprocess.TimeoutExpired:
            error_kind = "timeout"
        except KeyboardInterrupt:
            manifest["agents"][item["slug"]].update(status="interrupted", finished_utc=utcnow())
            atomic_json(root / "build_manifest.json", manifest)
            raise
        except OSError as exc:
            error_kind = type(exc).__name__
        quality = assess_output(out, item["request"])
        ok = (result_code == 0 and quality["valid"])
        manifest["agents"][item["slug"]] = {
            "status":"built" if ok else "failed", "request":item["request"],
            "finished_utc":utcnow(), "exit_code":result_code,
            "error_kind":error_kind, **quality,
        }
        atomic_json(root / "build_manifest.json", manifest)
        if ok:
            print(f"BUILT {item['specialty']} ({quality['mode']}; "
                  f"provisional={quality['provisional']}).", flush=True)
            completed += 1
        else:
            failed += 1
            print(f"FAILED {item['specialty']}. See builder terminal output; "
                  "the run manifest preserves failure status.", file=sys.stderr, flush=True)
            if not continue_on_error:
                break
    print(f"\nThis invocation: {completed} newly built, {failed} failed. "
          "Generated agents remain local and have NOT been evaluated on the 50 tasks.")
    print("Manifest:", root / "build_manifest.json")
    return 1 if failed else 0


def self_test() -> int:
    class Checks(unittest.TestCase):
        def test_requests_are_minimal(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/"req.txt"
                p.write_text("\n".join("Build a GIS agent specializing in "+s+"." for s in SPECIALTIES))
                self.assertEqual(len(requests(p)),10)
                p.write_text(p.read_text()+"\nUse a particular dataset.")
                with self.assertRaises(ValueError):requests(p)
        def test_names_distinct(self):
            self.assertEqual(len({slug(x) for x in SPECIALTIES}),10)
        def test_release_checks(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)
                skill=p/"SKILL.md";skill.write_text("# Knowledge\n")
                record={"request":"Build a GIS agent specializing in Cartography.","mode":"skill",
                        "skill_sha256":sha(skill),"review":{"errors":[]}}
                (p/"decision_record.json").write_text(json.dumps(record))
                self.assertTrue(assess_output(p,record["request"])["valid"])
                skill.write_text("changed")
                self.assertFalse(assess_output(p,record["request"])["valid"])
        def test_base_only(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)
                (p/"decision_record.json").write_text(json.dumps({"request":"a", "mode":"base_only","review":{"errors":[]}}))
                self.assertTrue(assess_output(p,"a")["valid"])
        def test_lock_rejects_change(self):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d);initialize(p,{"test":"v1"})
                with self.assertRaises(ValueError):initialize(p,{"test":"v2"})
        def test_missing_api_key_stops_without_creating_files(self):
            from unittest.mock import patch
            with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"OPENAI_API_KEY":""}):
                p=Path(d)/"run"
                from contextlib import redirect_stderr
                import io
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(execute(p, [], max_steps=45, timeout=10),2)
                self.assertFalse(p.exists())
        def test_mocked_batch_execution_and_resume(self):
            from unittest.mock import patch
            from types import SimpleNamespace
            import io
            from contextlib import redirect_stdout
            items = [{"specialty":s, "slug":slug(s), "request":f"Build a GIS agent specializing in {s}."}
                     for s in SPECIALTIES[:2]]
            calls=[]
            def fake_run(cmd, **kwargs):
                request=cmd[2]
                out=Path(cmd[cmd.index("--output")+1])
                out.mkdir(parents=True,exist_ok=True)
                (out/"SKILL.md").write_text("# Scientific skills\n",encoding="utf-8")
                (out/"decision_record.json").write_text(json.dumps({
                    "request":request,"mode":"skill","skill_sha256":sha(out/"SKILL.md"),
                    "review":{"errors":[]},"provisional":False
                }),encoding="utf-8")
                calls.append(request)
                return SimpleNamespace(returncode=0)
            with tempfile.TemporaryDirectory() as d, \
                    patch.object(sys.modules[__name__], "lock", return_value={"frozen":True}), \
                    patch.object(subprocess,"run", side_effect=fake_run), \
                    patch.dict(os.environ,{"OPENAI_API_KEY":"fake-for-unit-test"}), \
                    redirect_stdout(io.StringIO()):
                root=Path(d)/"run"
                self.assertEqual(execute(root,items,max_steps=45,timeout=30,limit=1),0)
                self.assertEqual(len(calls),1)
                self.assertEqual(execute(root,items,max_steps=45,timeout=30),0)
                self.assertEqual(len(calls),2)
                self.assertEqual(execute(root,items,max_steps=45,timeout=30),0)
                self.assertEqual(len(calls),2)
                self.assertEqual(len(read_existing(root/"build_manifest.json")["agents"]),2)

        def test_no_task_text_in_runner(self):
            self.assertNotIn("task_packages",requests.__code__.co_names)
            self.assertNotIn("question",requests.__code__.co_names)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


def main(argv=None) -> int:
    parser=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", nargs="?", default="plan", choices=("plan","run","status","self-test"))
    parser.add_argument("--run-dir", type=Path, default=DEFAULT_RUN,
                        help="Local ignored directory for a frozen construction batch")
    parser.add_argument("--only", choices=[slug(s) for s in SPECIALTIES],
                        help="Build one specialty; for safe incremental runs")
    parser.add_argument("--limit", type=int, help="Build at most N new agents in this invocation")
    parser.add_argument("--max-steps", type=int, default=100,
                        help="Maximum builder model steps per specialist")
    parser.add_argument("--timeout-minutes", type=int, default=120,
                        help="Safety timeout per agent build; not a walltime estimate")
    parser.add_argument("--continue-on-error", action="store_true")
    args=parser.parse_args(argv)
    if args.limit is not None and not 1 <= args.limit <= 10:
        parser.error("--limit must be 1..10")
    if not 3 <= args.max_steps <= 100 or not 5 <= args.timeout_minutes <= 360:
        parser.error("Invalid --max-steps or --timeout-minutes")
    if args.action=="self-test":return self_test()
    items=requests()
    if args.action=="plan":
        print("Ten minimal agent-construction requests (no future tasks or data):")
        for i,item in enumerate(items,1):print(f"{i:2}. {item['request']}")
        print("\nModel/fingerprint:", json.dumps(lock(args.max_steps),indent=2))
        print("\nLocal results:", args.run_dir / "agents")
        return 0
    if args.action=="status":
        show_status(args.run_dir, items)
        return 0
    return execute(args.run_dir,items,max_steps=args.max_steps,
                   timeout=args.timeout_minutes*60,only=args.only,
                   limit=args.limit,continue_on_error=args.continue_on_error)


if __name__=="__main__":
    raise SystemExit(main())
