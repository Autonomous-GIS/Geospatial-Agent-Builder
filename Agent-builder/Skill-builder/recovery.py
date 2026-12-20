"""Restore an explicitly selected failed build without changing its evidence."""
from __future__ import annotations

import json
from pathlib import Path
import shutil

from .research import digest


def files(root):
    root=Path(root)
    if root.is_symlink() or any(p.is_symlink() for p in root.rglob("*")):
        raise ValueError("Recovery material must not contain symlinks.")
    return {str(p.relative_to(root)):digest(p.read_bytes()) for p in sorted(root.rglob("*")) if p.is_file()}


def verify_attempt(attempt, instruction, task_id):
    if Path(attempt).is_symlink():
        raise ValueError("Recovery material must not contain symlinks.")
    attempt=Path(attempt).resolve(strict=True)
    record=json.loads((attempt/"record.json").read_text())
    if (record.get("builder_version")!=2 or record.get("phase")!="generation"
            or record.get("condition")!="C2_skill_builder" or record.get("task_id")!=task_id
            or record.get("model")!="gpt-6-luna" or record.get("mock") is not False
            or record.get("status") not in {"step_limit","incomplete","failed"}
            or record.get("instruction")!=instruction or record.get("instruction_sha256")!=digest(instruction)):
        raise ValueError("Only a matching unfinished generation can be continued.")
    inventory=files(attempt)
    inventory.pop("record.json",None)
    if inventory!=record.get("saved_files"):
        raise ValueError("Saved failed-attempt files changed; refusing recovery.")
    if not (attempt/"builder_state/project.json").is_file() or not (attempt/"builder_state/sources.json").is_file():
        raise ValueError("The failed attempt has no complete saved builder state.")
    state=json.loads((attempt/"builder_state/project.json").read_text())
    if not state.get("goal"):
        raise ValueError("The failed attempt has no recorded capability goal to continue.")
    root=Path(record.get("sandbox_root",""))
    if not root.is_absolute() or root.name in {"","/"}:
        raise ValueError("Missing original isolated root for safe path relocation.")
    return record


def restore_attempt(attempt, runtime, *, instruction, task_id):
    """Copy evidence verbatim; relocate registry paths and require fresh checks.

    No conversation transcript is replayed. The new agent receives a compact
    account of the saved project and can inspect the original saved materials.
    The original failed attempt remains immutable and separately accounted.
    """
    record=verify_attempt(attempt,instruction,task_id)
    attempt=Path(attempt).resolve(strict=True)
    if any(runtime.workspace.iterdir()) or (runtime.root/"_builder_state").exists():
        raise ValueError("Recovery requires a fresh private runtime.")
    shutil.copytree(attempt/"workspace",runtime.workspace,dirs_exist_ok=True)
    state_root=runtime.root/"_builder_state"
    shutil.copytree(attempt/"builder_state",state_root)
    old_root=record["sandbox_root"].rstrip("/")

    def relocate(value):
        if isinstance(value,str) and (value==old_root or value.startswith(old_root+"/")):
            return str(runtime.root)+value[len(old_root):]
        if isinstance(value,list):return [relocate(v) for v in value]
        if isinstance(value,dict):return {k:relocate(v) for k,v in value.items()}
        return value

    for name in ("project.json","sources.json","supplied_checks.json"):
        path=state_root/name
        if path.exists():
            path.write_text(json.dumps(relocate(json.loads(path.read_text())),indent=2)+"\n")
    path=state_root/"project.json"
    state=json.loads(path.read_text())
    prior_checks=state.get("checks",[])
    state.setdefault("prior_recovery_checks",[]).extend(prior_checks)
    state["checks"]=[]
    state["release"]=None
    path.write_text(json.dumps(state,indent=2)+"\n")
    # Only metadata paths are relocated. Source bytes remain hash-identical.
    from .research import ResearchLibrary
    library=ResearchLibrary(runtime)
    for source in library.sources.values():
        if source.get("raw_path"):library.verify(source)
    useful=[p for p in files(runtime.workspace) if not p.startswith(("research/","_tmp/","_executed/"))][:50]
    recent=[]
    for event in [e for e in record.get("trajectory",[]) if e.get("kind")=="tool"][-8:]:
        result=event.get("result",{})
        recent.append(dict(tool=event.get("name"),ok=result.get("ok"),passed=result.get("passed"),
                           error=str(result.get("error") or result.get("stderr") or "")[:600]))
    context=dict(origin_attempt=str(attempt),origin_record_sha256=digest((attempt/"record.json").read_bytes()),
        original_runtime_root=old_root,new_runtime_root=str(runtime.root),goal=state["goal"],rules=state["rules"],
        sources=[dict(id=s["id"],title=s["title"],status=s["status"],review=s.get("review"),
                      raw_path=s.get("raw_path"),text_path=s.get("text_path")) for s in library.sources.values()
                 if s.get("raw_path")],
        existing_workspace_files=useful,recent_tool_outcomes=recent,prior_checks_invalidated=len(prior_checks),
        source_bytes_unchanged=True,
        note="Continue the saved capability. Reuse its goal, accepted evidence and rules. Inspect saved helpers/cases, write or refine the candidate, run fresh checks, repair and publish. Old absolute paths in your own scripts may need repair; source bytes must remain intact. New research is needed only for a specific unresolved issue.")
    (runtime.workspace/"recovery_context.json").write_text(json.dumps(context,indent=2)+"\n")
    return context
