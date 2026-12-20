# Ten-agent no-policy construction experiment

This is the third agent condition: manually authored agents, the original policy-guided builder's skills, and new skills constructed by the independent no-policy builder. Preparation does not start paid builds or run benchmark questions.

The ten one-sentence requests are read unchanged from `Agent-builder/Benchmark/Temp/agent_build_requests.txt`, in their original order: Cartography, GIS Data Management, Spatial Analysis, Spatial Modeling, Web GIS, Urban Planning, Hydrology, Environmental Science, Public Health, and Disaster Management. Cartography is included in this batch. Do not supply prior skills, answers, benchmark questions or datasets to the builder.

The construction condition changes the builder instructions and tools to the no-policy baseline already provided. It adds no policy taxonomy, empirical allocation rules, reusable policy modules, or curated GIScience problem-solving guidance. The LLM may still select GIS knowledge using its own judgment and research. The unchanged Base Agent, model (`gpt-6-luna`), research interface and available provider credentials are used. This batch explicitly uses **medium reasoning effort**, as requested; the original automated builds used high reasoning effort. Reasoning effort is therefore an additional difference when interpreting a comparison. The original builder and Base Agent defaults are unchanged. Source hashes and exact requests are recorded. Provider access can change between dates; this setup cannot guarantee identical retrieved evidence.

The default queue uses **three workers** with **100 construction steps per agent** and a 7,200-second per-agent timeout, matching the previous nine-agent batch. Each worker is a separate process with fresh evidence and sibling release/research folders. Failed jobs retain their logs and usage; the queue proceeds to the next job without silently retrying or raising the limit.

From the repository root, prepare a plan without model or research calls:

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python \
  'Agent-builder/Agent Builder - No-Policy/build_agents.py' --workers 3 --dry-run
```

Launch all ten builds when ready:

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python -u \
  'Agent-builder/Agent Builder - No-Policy/build_agents.py' --workers 3
```

`--workers` supports 1–10. Both commands create a new directory under `Agent-builder/Benchmark/Temp/data/no_policy_agent_build_batches/<run-id>/`. A prepared dry-run is a reviewable plan; launching creates a fresh batch rather than overwriting that directory. `--run-dir` may specify a new directory, which must not already exist. Existing manual and policy-guided results are preserved.

The batch contains `build_plan.json`, `requests.json`, individual request text files, `source_lock.json` and `status.json`. Real builds additionally contain `logs/<specialty>/` and `agents/<specialty>/`, including:

- `release/SKILL.md` and the native `release/decision_record.json`
- isolated `research/`, the build result, and verification records
- `events.jsonl` API receipts and `usage.json` with tokens and elapsed seconds

`build_metrics.py` contains only API measurement utilities, equivalent to the original pilot accounting, and imports no policy-guided builder. The worker drops prompts, model outputs and private reasoning from usage receipts. Cached input and reasoning output are included within input/output totals; do not add them twice. Missing API usage remains unknown. A publication check validates the exact request, no-policy condition, native review, skill checksum and Base Agent skill loading. These checks do not grade scientific effectiveness. Native warnings and provisional releases are retained, without adding domain-specific release gates.

After the real batch finishes, create a skill index and token report:

```bash
/bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python \
  'Agent-builder/Agent Builder - No-Policy/summarize_build_batch.py' \
  --run-dir 'Agent-builder/Benchmark/Temp/data/no_policy_agent_build_batches/<run-id>'
```

The generated `RESULTS.md` links to all ten skills and records their usage. No smoke tests or 50-question evaluations are started by the construction runner.

Offline verification (no API calls):

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python \
  -m unittest discover -s 'Agent-builder/Agent Builder - No-Policy' -p 'test*.py' -v
```
