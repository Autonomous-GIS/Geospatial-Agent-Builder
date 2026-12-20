"""Goal, evidence, draft and release state. No topic-specific GIS templates."""
from __future__ import annotations

import json
from pathlib import Path
import re
import shutil

from .research import digest
from .validation import load_suite, run_suite, syntax_findings


def normal(text):
    return " ".join(text.split())


class SkillProject:
    def __init__(self, runtime, library, *, independent_suite=None):
        self.runtime=runtime;self.library=library
        self.state_path=library.state_root/"project.json"
        self.state=json.loads(self.state_path.read_text()) if self.state_path.exists() else dict(goal=None,rules={},checks=[],revisions=[],release=None)
        self.draft_dir=runtime.workspace/"draft"
        self.draft_dir.mkdir(exist_ok=True)
        self.draft=self.draft_dir/"SKILL.md"
        snapshot=library.state_root/"supplied_checks.json"
        self.independent_cases=load_suite(independent_suite) if independent_suite else load_suite(snapshot) if snapshot.exists() else None
        # A private immutable snapshot persists even if a programmatic caller
        # reopens the project without passing the original suite path again.
        if self.independent_cases:
            if snapshot.exists() and load_suite(snapshot)!=self.independent_cases:
                raise ValueError("Use a new build directory for a changed supplied reference suite.")
            snapshot.write_text(json.dumps(dict(cases=self.independent_cases),indent=2)+"\n")

    def save(self):
        self.state_path.write_text(json.dumps(self.state,indent=2,ensure_ascii=False)+"\n")

    def goal(self, title, purpose, intended_tasks, context, limits, decisions):
        if not title.strip() or len(purpose.strip())<15 or not intended_tasks or not decisions:
            raise ValueError("Describe the capability, intended tasks and consequential decisions first.")
        ids=[d.get("id") for d in decisions]
        if len(set(ids))!=len(ids) or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,50}",i or "") for i in ids):
            raise ValueError("Decision IDs must be unique simple names.")
        for d in decisions:
            if any(not isinstance(d.get(k),str) or not d[k].strip() for k in ("question","why_it_matters","verification")):
                raise ValueError("Each decision needs question, why_it_matters and verification.")
        goal=dict(title=title,purpose=purpose,intended_tasks=intended_tasks,context=context,limits=limits,decisions=decisions)
        if self.state["goal"]!=goal:
            self.state.update(goal=goal,rules={},checks=[],release=None)
        self.save()
        (self.runtime.workspace/"goal.json").write_text(json.dumps(goal,indent=2)+"\n")
        return dict(ok=True,goal=goal,note="Scope can be revised deliberately; revisions invalidate prior rule coverage and checks. No fixed provider quota is required.")

    def add_rule(self, rule_id, decision_id, trigger, action, limits, evidence, verification):
        goal=self.state["goal"]
        if not goal:raise ValueError("Set a clear goal before writing decision rules.")
        if decision_id not in {d["id"] for d in goal["decisions"]}:raise ValueError("Rule refers to an unknown decision.")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}",rule_id):raise ValueError("Use a simple rule ID.")
        if any(not isinstance(v,str) or len(v.strip())<10 for v in (trigger,action,limits,verification)):
            raise ValueError("A rule needs an applicable condition, action, limits and a concrete check.")
        if not evidence:raise ValueError("Link the rule to inspected evidence; unresolved hypotheses belong in limitations.")
        snapshots=[]
        for e in evidence:
            source=self.library.get(e["source_id"])
            if (source.get("review") or {}).get("verdict")!="accepted":raise ValueError("Review and accept useful sources first.")
            if decision_id not in source["review"]["decision_ids"]:raise ValueError("Source was not accepted for this decision.")
            self.library.verify(source)
            quote=e["quote"].strip()
            if not 15<=len(quote)<=1000 or normal(quote) not in normal(Path(source["text_path"]).read_text()):
                raise ValueError("Evidence quote must be a short exact passage in the saved full material.")
            snapshots.append(dict(source_id=source["id"],text_sha256=source["text_sha256"],quote=quote,
                                  url=source["url"],title=source["title"]))
        self.state["rules"][rule_id]=dict(id=rule_id,decision_id=decision_id,trigger=trigger,action=action,
            limits=limits,evidence=snapshots,verification=verification)
        self.state["release"]=None;self.save()
        return dict(ok=True,rule=self.state["rules"][rule_id],
            note="Exact evidence linkage is checked; semantic support still needs critical review. The rule will be included in the released skill.")

    def write_draft(self, markdown):
        if not self.state["goal"]:raise ValueError("Set the intended capability before drafting.")
        if len(markdown.strip())<100:raise ValueError("Draft is too short to describe useful guidance.")
        self.draft.write_text(markdown.strip()+"\n",encoding="utf-8")
        revision=self.draft_dir/"revisions";revision.mkdir(exist_ok=True)
        path=revision/f"{len(self.state['revisions'])+1:03d}.md"
        path.write_bytes(self.draft.read_bytes())
        self.state["revisions"].append(dict(path=str(path),sha256=digest(path.read_bytes())))
        self.state["release"]=None;self.save()
        return dict(ok=True,draft_path=str(self.draft),python_syntax_errors=syntax_findings(markdown),
            note="Draft is in the code-accessible workspace. Repair it with Python or write_draft, then run checks before publishing.")

    def asset_hashes(self):
        files={}
        for p in sorted(self.draft_dir.rglob("*")):
            if p.is_symlink():raise ValueError("Skill package may not contain symlinks.")
            if p.is_file() and "revisions" not in p.relative_to(self.draft_dir).parts and "__pycache__" not in p.parts:
                files[str(p.relative_to(self.draft_dir))]=digest(p.read_bytes())
        return files

    def checks(self, cases_path, execute):
        if not self.draft.is_file():raise ValueError("Write the draft before testing it.")
        if cases_path is None:
            if not self.independent_cases:raise ValueError("No independently supplied check suite is configured.")
            cases=self.independent_cases;origin="supplied_reference_suite"
        else:
            path=self.library._own_file(cases_path)
            cases=load_suite(path);origin="builder_authored"
        if any(not str(c["module"]).startswith("draft/") or
               not (self.runtime.workspace/c["module"]).resolve().is_relative_to(self.draft_dir.resolve())
               for c in cases):
            raise ValueError("Checks must exercise helpers shipped inside draft/, not unrelated workspace code.")
        # A continued/edited package can carry bytecode with a matching coarse
        # timestamp and size. Check the current source, never stale compiled code.
        for cache in sorted(self.draft_dir.rglob("__pycache__"),key=lambda p:len(p.parts),reverse=True):
            if cache.is_symlink():raise ValueError("Skill package may not contain symlinks.")
            if cache.is_dir():shutil.rmtree(cache)
        before=self.asset_hashes()
        result=run_suite(cases,self.runtime.workspace,execute,origin=origin)
        after=self.asset_hashes()
        if before!=after:
            result.update(passed=False,error="Candidate files changed while checks ran; rerun after repairs.")
        result.update(draft_sha256=digest(self.draft.read_bytes()),asset_hashes=after,
                      goal_sha256=digest(json.dumps(self.state["goal"],sort_keys=True)),
                      rule_sha256=digest(json.dumps(self.state["rules"],sort_keys=True)))
        self.state["checks"].append(result);self.state["release"]=None;self.save()
        folder=self.runtime.workspace/"validation";folder.mkdir(exist_ok=True)
        (folder/f"checks_{len(self.state['checks']):03d}.json").write_text(json.dumps(result,indent=2)+"\n")
        return dict(ok=True,**result,note="Executed and passed are separate. Self-authored cases do not establish independent validation or improvement over a baseline.")

    def status(self):
        blockers=[];warnings=[];goal=self.state["goal"]
        if not goal:blockers.append("No capability goal.")
        rules=self.state["rules"]
        covered={r["decision_id"] for r in rules.values()}
        if goal:
            for d in goal["decisions"]:
                if d["id"] not in covered:blockers.append("No evidence-backed rule for decision "+d["id"])
        for rule in rules.values():
            for e in rule["evidence"]:
                try:
                    s=self.library.get(e["source_id"]);self.library.verify(s)
                    if s["text_sha256"]!=e["text_sha256"]:raise ValueError("Evidence was re-parsed; recheck rule support.")
                    if (s.get("review") or {}).get("verdict")!="accepted" or rule["decision_id"] not in s["review"]["decision_ids"]:
                        raise ValueError("Evidence acceptance/applicability changed.")
                except ValueError as exc:blockers.append(f"Rule {rule['id']}: {exc}")
        if not self.draft.is_file():blockers.append("No draft skill.")
        else:
            for e in syntax_findings(self.draft.read_text()):blockers.append(f"Python example {e['block']} line {e['line']}: {e['message']}")
        assets=self.asset_hashes()
        import ast
        for relative in assets:
            if relative.endswith(".py"):
                try:ast.parse((self.draft_dir/relative).read_text())
                except SyntaxError as exc:blockers.append(f"Helper {relative} line {exc.lineno}: {exc.msg}")
        goal_hash=digest(json.dumps(goal,sort_keys=True))
        rule_hash=digest(json.dumps(self.state["rules"],sort_keys=True))
        current=[c for c in self.state["checks"] if c.get("asset_hashes")==assets and c.get("goal_sha256")==goal_hash
                 and c.get("rule_sha256")==rule_hash]
        latest={}
        for c in current:latest[(c["origin"],c["suite_sha256"])]=c
        if any(not c["passed"] for c in latest.values()):blockers.append("Current candidate has failing executable checks.")
        passed=[c for c in latest.values() if c["passed"]]
        if not passed:warnings.append("No passing executable checks for the current files; only structural review is available.")
        if not any(c["origin"]=="supplied_reference_suite" for c in passed):warnings.append("No independently supplied reference suite has passed.")
        if self.independent_cases and not any(c["origin"]=="supplied_reference_suite" for c in passed):
            blockers.append("The configured supplied reference suite must pass on the current candidate.")
        warnings.append("Source acceptance and quotations do not prove semantic correctness; external review and unseen-task evaluation remain necessary.")
        return dict(ok=True,goal=goal,blockers=blockers,warnings=warnings,
                    decisions_covered=sorted(covered),rules=len(rules),current_checks=list(latest.values()),
                    draft_path=str(self.draft),asset_hashes=assets,release=self.state["release"])

    def publish(self, skill_name, limitations, allow_provisional):
        status=self.status()
        if status["blockers"]:return dict(ok=False,published=False,**{k:status[k] for k in ("blockers","warnings")})
        passed=[c for c in status["current_checks"] if c["passed"]]
        if not passed and not allow_provisional:
            return dict(ok=False,published=False,blockers=["Run executable checks, or explicitly request a provisional release with limitations."],warnings=status["warnings"])
        if allow_provisional and not limitations:
            raise ValueError("State limitations explicitly for a provisional release.")
        label="supplied_checks_passed" if any(c["origin"]=="supplied_reference_suite" for c in passed) else "self_checks_passed" if passed else "provisional"
        stem=re.sub(r"[^A-Za-z0-9_-]+","_",skill_name).strip("_")[:80]
        if not stem:raise ValueError("A skill name is required.")
        body=self.candidate_markdown()
        if syntax_findings(body):raise ValueError("Rendered rule text introduced invalid Python; correct it before release.")
        body+="\n## Build verification status\n\n"+label+". This does not establish superiority to the base model.\n"
        if limitations:body+="\n"+"\n".join("- "+s for s in limitations)+"\n"
        release_number=len(self.state.get("release_history",[]))+1
        target=self.runtime.skills/f"{stem}_r{release_number:03d}"
        if target.exists():raise ValueError("Release version already exists; do not overwrite a published package.")
        target.mkdir(parents=True)
        # Export exactly the files whose hashes were checked, excluding revision history.
        for relative in status["asset_hashes"]:
            src=self.draft_dir/relative;dst=target/relative
            dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes())
        (target/"SKILL.md").write_text(body,encoding="utf-8")
        release=dict(skill_path=str(target/"SKILL.md"),skill_sha256=digest(body),status=label,
            asset_hashes=status["asset_hashes"],goal_sha256=digest(json.dumps(self.state["goal"],sort_keys=True)),
            rule_sha256=digest(json.dumps(self.state["rules"],sort_keys=True)),limitations=limitations,
            export_hashes={relative:digest((target/relative).read_bytes()) for relative in status["asset_hashes"]})
        self.state["release"]=release;self.state.setdefault("release_history",[]).append(release);self.save()
        (target/"build_report.json").write_text(json.dumps(dict(release=release,goal=self.state["goal"],
            rules=self.state["rules"],checks=status["current_checks"],warnings=status["warnings"]),indent=2)+"\n")
        return dict(ok=True,published=True,**release,warnings=status["warnings"])

    def candidate_markdown(self):
        body=self.draft.read_text().rstrip()+"\n\n## Decision rules and supporting evidence\n"
        for rule in self.state["rules"].values():
            body+=f"\n### {rule['id']}\n\nWhen: {rule['trigger']}\n\nAction: {rule['action']}\n\nLimits: {rule['limits']}\n\nCheck: {rule['verification']}\n\nSources: "
            body+=", ".join(f"[{e['title']}]({e['url']})" for e in rule["evidence"])+"\n"
        return body

    def release_current(self):
        release=self.state["release"]
        if not release:return False
        path=Path(release["skill_path"])
        return (not self.status()["blockers"] and path.is_file() and digest(path.read_bytes())==release["skill_sha256"]
            and self.asset_hashes()==release["asset_hashes"]
            and all((path.parent/relative).is_file() and not (path.parent/relative).is_symlink()
                    and digest((path.parent/relative).read_bytes())==expected
                    for relative,expected in release.get("export_hashes",{}).items())
            and digest(json.dumps(self.state["rules"],sort_keys=True))==release["rule_sha256"])
