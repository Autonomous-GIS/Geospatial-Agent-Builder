"""Flexible autonomous builder using an evidence workspace and real check results."""
from __future__ import annotations

import json
from pathlib import Path
import time
import uuid

from agent_runtime import AgentRuntime, Recorder, scoped
from general_agent import (GeneralWebAgent, execute_python,
    view_workspace_image, serialize_function_call_output)
from skill_builder_agent import _function_tool, _ClosedBookSkillAgent

from .project import SkillProject
from .research import ResearchError, ResearchLibrary, scrub


class ResearchRuntime(AgentRuntime):
    """Generated code can inspect its materials, but cannot access host/network."""
    def _linux_python_command(self, script):
        command=super()._linux_python_command(script)
        if "--unshare-net" not in command:command.insert(1,"--unshare-net")
        return command

    def python_command(self, script):
        command=super().python_command(script)
        if command[0]=="/usr/bin/sandbox-exec":command[2]+="(deny network*)"
        return command


def tool(name, description, properties):
    return _function_tool(name,description,properties,list(properties))


STRING={"type":"string"}
NULLABLE_STRING={"type":["string","null"]}
STRINGS={"type":"array","items":STRING}
DECISION={"type":"object","properties":{k:STRING for k in ("id","question","why_it_matters","verification")},
          "required":["id","question","why_it_matters","verification"],"additionalProperties":False}
EVIDENCE={"type":"object","properties":{"source_id":STRING,"quote":STRING},
          "required":["source_id","quote"],"additionalProperties":False}

TOOLS=[
    tool("set_skill_goal","Define or deliberately revise the reusable capability and the decisions the skill must support.",
         dict(title=STRING,purpose=STRING,intended_tasks=STRINGS,context=STRING,limits=STRINGS,
              decisions={"type":"array","items":DECISION})),
    tool("search_sources","Discover compact leads. Choose provider and focused query adaptively; no source quota is required.",
         dict(provider={"type":"string","enum":["web","papers","github","stackexchange"]},query=STRING,
              limit={"type":"integer","minimum":1,"maximum":15},site=STRING)),
    tool("read_source","Acquire and inspect full material. Supply an existing source_id, or a new public URL (other field null).",
         dict(source_id=NULLABLE_STRING,url=NULLABLE_STRING,material_type={"type":"string","enum":["paper","documentation","code","discussion","other"]})),
    tool("inspect_source","Read selected lines or find terms in a full saved source; bounded output with line locators.",
         dict(source_id=STRING,query=STRING,start_line={"type":"integer","minimum":1},max_lines={"type":"integer","minimum":1,"maximum":160})),
    tool("register_parsed_source","Register a custom Python parser's separate text output; retain original raw evidence.",
         dict(source_id=STRING,path=STRING,description=STRING)),
    tool("review_source","Accept, reject or mark a source uncertain for particular goal decisions. Accepted sources must be read.",
         dict(source_id=STRING,verdict={"type":"string","enum":["accepted","rejected","uncertain"]},reason=STRING,decision_ids=STRINGS)),
    tool("record_rule","Record a conditional action, its limits, exact evidence passages, and a concrete verification method.",
         dict(rule_id=STRING,decision_id=STRING,trigger=STRING,action=STRING,limits=STRING,
              evidence={"type":"array","items":EVIDENCE},verification=STRING)),
    tool("execute_python","Write and execute your own offline code to inspect materials, repair parsing, edit drafts and test ideas. Files persist in your workspace.",
         dict(code=STRING)),
    tool("view_workspace_image","Inspect actual pixels of a workspace image when appearance matters.",dict(path=STRING,question=STRING)),
    tool("write_draft","Save/revise the main skill in workspace/draft/SKILL.md. Supporting helpers can be written there using Python.",dict(markdown=STRING)),
    tool("run_checks","Execute explicit function cases and compare actual return values with reference values. null selects an independently supplied suite, otherwise a workspace JSON file is self-authored.",
         dict(cases_path=NULLABLE_STRING)),
    tool("compare_skill","Get fresh no-tool baseline and skill-guided answers to the same questions. Advisory comparison only: no automatic correctness or improvement claim.",dict(questions=STRINGS)),
    tool("builder_status","Inspect goal coverage, source/draft integrity, checks and publication blockers.",{}),
    tool("publish_skill","Publish a versioned local package if structural checks pass. Provisional publication needs explicit limitations; no label proves universal correctness.",
         dict(skill_name=STRING,limitations=STRINGS,allow_provisional={"type":"boolean"})),
]


class SkillBuilderAgent(GeneralWebAgent):
    def __init__(self, *, runtime, independent_suite=None, http=None, require_build=False, **kwargs):
        if not isinstance(runtime,ResearchRuntime) or not runtime.sandbox:
            raise ValueError("Skill Builder requires a sandboxed ResearchRuntime; do not run generated code unrestricted.")
        kwargs.pop("skill_markdown",None);kwargs.pop("skill_name",None)
        super().__init__(runtime=runtime,skill_markdown="",skill_name="Skill Builder",**kwargs)
        self.library=ResearchLibrary(runtime,http=http)
        self.project=SkillProject(runtime,self.library,independent_suite=independent_suite)
        self.require_build=require_build
        # Keep research guidance aligned with the isolated runtime.
        self.system_prompt=("You are an autonomous research, programming and skill-building agent. "
            "Use your judgment to select tools and adapt to observations. Provide conclusions, evidence and "
            "material assumptions; never expose private chain-of-thought. Each Python call starts a fresh "
            "process; files persist but variables do not. Inspect actual image pixels when visual judgments matter.\n\n"+
            (Path(__file__).parent/"INSTRUCTIONS.md").read_text()+
            f"\n\nRUN PATHS: workspace={runtime.workspace}; data={runtime.data}. "
            "Use the declared builder tools. There is no direct web_search tool: use search_sources. "
            "Generated Python has no network access. Research HTTP and credentials remain in trusted source tools.")
        self.turn_system_prompt=self.system_prompt
        self.handlers={
            "set_skill_goal":self.project.goal,"search_sources":self.library.search,"read_source":self._read,
            "inspect_source":self.library.inspect,"register_parsed_source":self.library.register_parsed,
            "review_source":self._review,"record_rule":self.project.add_rule,
            "execute_python":execute_python,"view_workspace_image":view_workspace_image,
            "write_draft":self.project.write_draft,"run_checks":lambda cases_path:self.project.checks(cases_path,execute_python),
            "compare_skill":self._compare,"builder_status":self.project.status,"publish_skill":self.project.publish,
        }

    def _read(self,source_id,url,material_type):
        if bool(source_id)==bool(url):raise ValueError("Supply source_id or url, not both/neither.")
        if url:source_id=self.library.add("web",url,url)["id"]
        source=self.library.get(source_id)
        previous=source["metadata"].get("material_type")
        if material_type=="paper" and previous!="paper" and source["provider"]!="papers":
            acquired={s.get("raw_sha256") for s in self.library.sources.values()
                      if (s["provider"]=="papers" or s["metadata"].get("material_type")=="paper") and s.get("raw_sha256")}
            if source.get("raw_sha256") not in acquired and len(acquired)>=self.library.max_papers:
                raise ResearchError("The five-paper limit includes papers reached through direct URLs.")
        source["metadata"]["material_type"]="paper" if source["provider"]=="papers" or previous=="paper" else material_type
        self.library.save()
        return self.library.read(source_id)

    def _review(self,source_id,verdict,reason,decision_ids):
        goal=self.project.state["goal"]
        if verdict=="accepted" and (not goal or not set(decision_ids)<= {d["id"] for d in goal["decisions"]}):
            raise ValueError("Accepted evidence must address known goal decisions.")
        return self.library.review(source_id,verdict,reason,decision_ids)

    def _compare(self,questions):
        if not self.project.draft.is_file():raise ValueError("Write a candidate before comparing.")
        if not 1<=len(questions)<=4:raise ValueError("Use 1–4 focused comparison questions.")
        comparisons=[]
        for index,question in enumerate(questions,1):
            answers={}
            for label,markdown in (("baseline",""),("skill",self.project.candidate_markdown())):
                # Fresh root, no memory, no retrieval/Python during this advisory
                # check. Pretraining remains present in BOTH conditions.
                root=self.library.state_root/"comparisons"/f"{uuid.uuid4().hex}_{label}"
                recorder=Recorder(root/"events.jsonl")
                runtime=ResearchRuntime(root,root/"workspace",root/"input",root/"skills",recorder=recorder,sandbox=True)
                agent=_ClosedBookSkillAgent(runtime=runtime,skill_markdown=markdown,model=self.model,
                    reasoning_effort=self.reasoning_effort,experience_enabled=False,max_steps=1,
                    show_tool_activity=False,show_memory_activity=False,show_web_activity=False,
                    accounting_role=f"skill_check_{index}_{label}")
                agent.system_prompt=("Answer the question using your existing knowledge and the guidance below, if any. "
                    "No tools or external retrieval are available. State assumptions and limitations.\n\n"+markdown)
                agent.turn_system_prompt=agent.system_prompt
                try:
                    answers[label]=dict(answer=agent.ask(question),status=agent.last_run_status)
                except Exception as exc:
                    answers[label]=dict(error=scrub(f"{type(exc).__name__}: {exc}"),status="failed")
                finally:
                    # Failed calls still count. Keep their starts/responses in
                    # the parent ledger as well as the child's original log.
                    if self.runtime.recorder:
                        for event in recorder.events:
                            event=dict(event);kind=event.pop("kind")
                            self.runtime.recorder.emit(kind,**event)
            comparisons.append(dict(question=question,answers=answers))
        succeeded=all(a["status"]=="completed" for row in comparisons for a in row["answers"].values())
        output=dict(ok=succeeded,comparison_performed=True,correctness_established=False,
            independent_validation=False,results=comparisons,
            note="These cases are builder-authored and the underlying LLM already has knowledge. Verify against evidence; this is not an automatic pass or an added-value estimate.")
        path=self.runtime.workspace/"validation";path.mkdir(exist_ok=True)
        (path/f"comparison_{uuid.uuid4().hex}.json").write_text(json.dumps(output,indent=2)+"\n")
        return output

    def _run_model(self):
        return self.client.responses.create(model=self.model,instructions=self.turn_system_prompt+self._budget_note(),
            input=self._model_input_items(),reasoning={"effort":self.reasoning_effort},
            tools=self._available_tools(),tool_choice="auto",parallel_tool_calls=False,stream=True)

    def _available_tools(self):
        if self.project.draft.is_file():return TOOLS
        # These tools actually require a candidate. Do not invite calls that
        # can only fail while research/helpers exist but SKILL.md does not.
        return [t for t in TOOLS if t["name"] not in {"run_checks","compare_skill","publish_skill"}]

    def _budget_note(self):
        """Expose progress and the actual remaining allowance without fixing a research sequence."""
        if not (self.project.state["goal"] or getattr(self,"require_build",False)):
            return ""
        remaining=max(0,self.max_steps-getattr(self,"main_turns_used",0))
        goal=self.project.state["goal"]
        decisions=len(goal["decisions"]) if goal else 0
        covered=len({r["decision_id"] for r in self.project.state["rules"].values()})
        draft=self.project.draft.is_file()
        note=(f"\n\nBUILD PROGRESS: {remaining} model responses remain, including the next response. "
              f"Goal set: {bool(goal)}; decisions covered: {covered}/{decisions}; "
              f"draft exists: {draft}; recorded check runs: {len(self.project.state['checks'])}; "
              f"release recorded: {bool(self.project.state['release'])}. "
              "Recorded checks may be stale; publication still requires current checks. ")
        if goal and not draft and (covered>=decisions or remaining<=max(6,self.max_steps//2)):
            note+=("Write the candidate now with write_draft using the useful evidence already collected. "
                   "State gaps explicitly and refine the draft as needed; do not postpone all drafting until research ends. ")
        if remaining<=min(12,max(6,self.max_steps//3)):
            note+=("Reserve these remaining responses for drafting, executable checks, repairing material failures, "
                   "and publishing. More retrieval should address a specific blocking knowledge gap. "
                   "Optional closed-book comparisons and extra source collection can wait. "
                   "Never bypass failed checks or drop important scope solely to finish. ")
        return note

    def _released_answer(self):
        release=self.project.state["release"]
        return (f"Published skill package: {release['skill_path']}. "
                f"Recorded build status: {release['status']}. "
                "This status does not establish improvement on unseen tasks.")

    def _consume_stream(self,stream):
        """Buffer candidate final text until publication checks permit it."""
        if hasattr(stream,"output"):
            self._record_token_usage(stream)
            if getattr(stream,"status","completed")!="completed":
                raise RuntimeError("Model response was incomplete or failed; no completed build is claimed.")
            return stream
        response=None
        for event in stream:
            kind=getattr(event,"type","")
            if kind in {"response.completed","response.incomplete","response.failed"}:
                response=getattr(event,"response",None)
            elif kind=="error":
                raise RuntimeError(scrub(getattr(event,"message","Model stream failed.")))
        if response is None and callable(getattr(stream,"get_final_response",None)):
            response=stream.get_final_response()
        if response is None:
            raise RuntimeError("Model stream ended without a response; draft and logs are preserved.")
        self._record_token_usage(response)
        if getattr(response,"status","completed")!="completed":
            raise RuntimeError("Model response was incomplete or failed; no completed build is claimed.")
        return response

    @scoped
    def execute_call(self,name,arguments):
        started=time.monotonic()
        try:
            if name not in self.handlers:raise ValueError("Unknown builder tool.")
            result=self.handlers[name](**arguments)
        except ResearchError as exc:
            result=dict(ok=False,error=scrub(str(exc)),retry_at=exc.retry_at,http_status=exc.status)
        except Exception as exc:
            result=dict(ok=False,error=scrub(f"{type(exc).__name__}: {exc}"))
        if name not in {"execute_python","view_workspace_image"} and self.runtime.recorder:
            self.runtime.recorder.emit("tool",name=name,arguments=arguments,result=result,seconds=time.monotonic()-started)
        return result

    @scoped
    def ask(self,user_message,image_paths=None):
        self._maybe_compact_history(user_message);self._prepare_turn_prompt()
        self.last_turn_trace=[];self.last_answer_streamed=False;self.last_run_status="running"
        self.main_turns_used=0
        self.user_turn_starts.append(len(self.input_items))
        self.input_items.append(self._user_message_item(user_message,image_paths))
        blocked_finals=0
        for _ in range(self.max_steps):
            response=self._consume_stream(self._run_model());self.input_items.extend(response.output)
            self.main_turns_used+=1
            calls=[c for c in response.output if getattr(c,"type",None)=="function_call"]
            if calls:
                for call in calls:
                    try:arguments=json.loads(call.arguments)
                    except (TypeError,ValueError):arguments={}
                    result=self.execute_call(call.name,arguments)
                    if self.show_tool_activity:print(f"{call.name}: {'ok' if result.get('ok') else 'needs attention'}",flush=True)
                    self.last_turn_trace.append(f"{call.name}: {'ok' if result.get('ok') else 'needs attention'}")
                    self.input_items.append(dict(type="function_call_output",call_id=call.call_id,
                                                 output=serialize_function_call_output(result)))
                    if call.name=="view_workspace_image" and result.get("ok"):
                        self.input_items.append(self._user_message_item("Inspect the requested image pixels and continue.",[result["image_path"]]))
                continue
            text=response.output_text.strip()
            if text:
                if (self.project.state["goal"] or getattr(self,"require_build",False)) and not self.project.release_current():
                    blocked_finals+=1
                    if blocked_finals>=3:
                        self.last_run_status="incomplete"
                        return "Skill build remains incomplete. No current released package passed the publication checks. Inspect the goal, draft and build logs."
                    self.input_items.append(dict(role="user",content="Continue this requested build: no current package has been published. Use builder_status, repair material issues, then publish_skill with honest check status; explain genuine external blockers."))
                    continue
                self.last_run_status="completed"
                release=self.project.state["release"]
                if release:
                    text+=f"\n\nRecorded build status: {release['status']}. Package: {release['skill_path']}. "
                    text+="This status does not establish improvement on unseen tasks."
                return text
            self.input_items.append(dict(role="user",content="Continue using the observations, or report a concrete remaining limitation."))
        # Publishing on the last allowed tool turn is a completed build even
        # when no extra model turn remains to narrate the already verified release.
        if self.project.release_current():
            self.last_run_status="completed"
            return self._released_answer()
        self.last_run_status="step_limit"
        return "The builder reached its step limit. Any draft and research are preserved; this is not a completed or validated skill build."

