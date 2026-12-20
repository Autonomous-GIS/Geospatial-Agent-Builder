# GIS Agent Builder

Build specialized GIS agents by **empirical knowledge allocation**, not tool development. The builder identifies responsibilities in the requested agent, consults the 30 operational policies derived from the experiments, researches relevant GIScience evidence, and creates local instructions for the unchanged Base Agent. It does not need to know the agent's future questions or datasets.

## Files

| File | Purpose |
| --- | --- |
| `builder.py` | Agent Builder: responsibility classification, policy lookup, research orchestration, skill review, local publication, CLI |
| `policies.json` | Exactly 30 operational category policies and 12 knowledge modules, extracted from `../Policies.md` |
| `INSTRUCTIONS.md` | Builder operating instructions and concise GIScience reasoning foundation, adapted from `../Spatial Problem Solving.md` |
| `research.py` | Adapted source search, acquisition, inspection and provenance library from `../Skill-builder/research.py` |
| `test_builder.py` | Offline policy, assembly and publication regression tests |
| `requirements.txt` | Dependencies for the Base Agent and research interface |

The original `Policies.md`, `Spatial Problem Solving.md`, `Skill-builder/`, and `Base agent/` remain unchanged. `policies.json` is a deliberate snapshot: refresh it only if the empirical source policies change.

## Run

Install dependencies into a suitable Python environment:

```bash
pip install -r 'Agent-builder/Agent Builder/requirements.txt'
```

Set `OPENAI_API_KEY` and the Base Agent's web-search credentials in your environment. A `GITHUB_TOKEN` is required for authenticated GitHub code search; OpenAlex and Stack Exchange support optional API keys. Never commit secrets to Git.

```bash
python 'Agent-builder/Agent Builder/builder.py' \
  'Build an agent for spatial healthcare accessibility' \
  --output ./generated/health-access
```

Outputs are **local**, never pushed to GitHub. Research intermediates live separately in `./generated/.agent-builder-work-health-access/` by default; use `--workspace` to change this. `--overwrite` explicitly permits reusing a non-empty output folder.

Construction defaults to 100 model steps. Use `--max-steps` to choose a smaller budget (3–100). The Base Agent also defaults to 100 execution steps per question.

A specialized release contains `SKILL.md` and `decision_record.json`. If policies justify no additional domain theory, only `decision_record.json` is produced (`mode: base_only`). The record contains the responsibilities, category decisions, chosen and applied modules, evidence, and review status.

Run the assembled specialist on the unchanged Base Agent:

```bash
python 'Agent-builder/Base agent/general_agent.py' --skill ./generated/health-access/SKILL.md
```

For a base-only build, run `python 'Agent-builder/Base agent/general_agent.py'` without `--skill`.

## Validation and research boundaries

- The taxonomy classifies the **requested agent's responsibilities at construction time**, not unseen data anomalies.
- Compact/richer allocations are provisional experimental guidance, not guarantees of superiority. Relevant modules are combined without repetition.
- Source research supports OpenAlex papers, GitHub code, GIS Stack Exchange and the web. Search snippets are leads, not verified evidence; inaccessible research must be reported.
- The output is reusable geographic reasoning, **not new tools, domain API credentials, or hard-coded future workflows**.
- Build checks cover structure, policy consistency, source integrity and review state. They do **not** demonstrate performance on unseen GIS tasks.

Run offline tests without credentials or network access:

```bash
python -m unittest discover -s 'Agent-builder/Agent Builder' -p 'test_builder.py' -v
```

Scientific evaluation should separately compare policy-built agents on held-out GIS questions, emphasizing geographic problem understanding and method choice.
