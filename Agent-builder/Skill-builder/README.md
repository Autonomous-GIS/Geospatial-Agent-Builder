# Skill Builder

The Skill Builder creates **reusable, evidence-grounded knowledge** for specialized GIS agents. It starts with a capability request, identifies the geographic and methodological decisions an agent should understand, researches the relevant evidence, and produces a portable `SKILL.md` package. It does not assume the wording, input data, or failure mode of a future task.

## Core workflow

1. **Define the capability.** Record intended tasks, scope, limitations, and consequential decisions.
2. **Gather applicable evidence.** Search scientific literature, documentation, GitHub code, and technical discussions. Inspect sources rather than treating search results as verified evidence.
3. **Build decision guidance.** Explain relevant concepts, alternative methods, selection conditions, assumptions, failure modes, and ways to verify results. Link key rules to exact inspected source passages.
4. **Draft the skill.** Write `draft/SKILL.md`, with optional supporting Python helpers and resources. Keep guidance adaptive rather than prescribing one workflow for every task.
5. **Check and revise.** Test runnable helpers against explicit expected outputs. Track the distinction between self-authored tests and independently supplied cases.
6. **Publish.** Package the checked skill, support files, cited rules, and a report. An untested conceptual package can only be labelled provisional.

The full guidance used by the agent is in [INSTRUCTIONS.md](INSTRUCTIONS.md).

## Files

| File | Purpose |
| --- | --- |
| `agent.py` | Orchestrates the skill-building agent, its tools, and research runtime |
| `project.py` | Manages goals, evidence-backed rules, drafts, checks, and publication |
| `research.py` | Retrieves, records, inspects, and verifies research materials |
| `validation.py` | Runs executable cases and compares results with expected values |
| `recovery.py` | Restores an unfinished saved build while preserving evidence integrity |
| `INSTRUCTIONS.md` | Behavioral guidance for constructing scientifically useful skills |

## Research and validation

Sources are selected for their relevance to the capability and its decisions. The builder verifies quoted passages and retained source files but does **not** interpret a valid quotation as proof that a proposed rule is correct. Acquired paper materials are limited to five unique items per build; the builder can use other relevant documentation and code.

Generated Python runs in a sandbox without network or credential access. Retrieval is handled by trusted source tools. Drafts, supporting resources, check results, and usage logs are retained.

Executable checks compare function outputs with reference results. Self-authored cases, independently supplied reference cases, and the optional `compare_skill` tool provide different kinds of evidence. `compare_skill` contrasts answers **with and without a candidate skill**; it does not grade scientific correctness automatically.

Publication records one of three check statuses: `self_checks_passed`, `supplied_checks_passed`, or `provisional`. None guarantees that a future agent will choose the best geographic method.

## Output structure

```text
output/
  request.txt
  run_record.json
  final_response.md
  logs/events.jsonl
  workspace/
    goal.json
    research/
    draft/SKILL.md
    draft/...
    validation/
  _builder_state/
  skills/<skill_name>_r001/
    SKILL.md
    build_report.json
    ...
```

The published skill directory contains the supporting files it references. Moving only `SKILL.md` may break executable helpers.

## Integration

This folder contains the builder's component modules, **not a standalone command-line application**. The agent depends on runtime/provider modules including `agent_runtime`, `general_agent`, `skill_builder_agent`, and the source integrations referenced by `research.py`. An integrating application must provide those dependencies, a sandboxed `ResearchRuntime`, and model configuration. The agent entry point is `SkillBuilderAgent`.

The source folder name `Skill-builder` also requires appropriate Python packaging/import-path configuration before using its relative imports. No experimental runner or server command is bundled here. A published package should be evaluated on independent tasks before claiming improved downstream geographic reasoning.
