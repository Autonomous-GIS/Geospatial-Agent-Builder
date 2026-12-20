# Building the other nine specialists

The existing Cartography pilot is preserved. This batch builds the remaining
nine specialties using only the standard one-sentence requests in
`Benchmark/Temp/agent_build_requests.txt`:

- GIS Data Management
- Spatial Analysis
- Spatial Modeling
- Web GIS
- Urban Planning
- Hydrology
- Environmental Science
- Public Health
- Disaster Management

## Launch

```bash
conda activate /bigdata/s0/abk6234/conda_envs/gis_skill_builder
cd /bigdata/s0/abk6234/Agent-Maker
python 'Agent-builder/Agent Builder/build_remaining_agents.py' --workers 3
```

The default is three concurrent processes. Each process constructs one agent
with the existing Agent Builder and immediately frees its queue slot when it
finishes. For new runs on this branch, model: `gpt-6-luna`; reasoning effort: `medium`; maximum construction
steps: 100. The archived original batch used `high`; no historical execution is changed by these instructions. The default per-build process timeout is 7,200 seconds. `--dry-run`
writes a plan without calling an agent or API.

No benchmark questions, data, manual responses, automated evaluation results,
or pilot-test answers are supplied to the builders. Each builder receives only
its own canonical role request and has a separate research workspace and
release directory. The policy catalog and builder instructions remain the
existing versions. Native publication and evidence-review guards are retained.

## Files

Each invocation creates a new local, Git-ignored directory under:

```text
Agent-builder/Benchmark/Temp/data/agent_build_batches/<run_id>/
  source_lock.json
  status.json
  events.jsonl
  existing_cartography.json
  logs/<specialty>/
    invocation.json
    stdout.log
    stderr.log
  agents/<specialty>/
    request.txt
    release/
      SKILL.md                 # only when policy allocation warrants it
      decision_record.json
    research/
    events.jsonl               # API usage receipts and tool metadata
    usage.json
    build_result.json
    verification.json
    status.json
```

`status.json` records the queue and running subprocess IDs. SIGTERM to its
`runner_pid` stops active process groups and cancels pending jobs. Failed jobs
retain their logs and partial research; retries are not automatic. Existing
release directories are never overwritten by a new invocation.

The worker records API-reported input/output usage, cached input and reasoning
output breakdowns, model call counts, source checksums and duration. Cached
input and reasoning output are included in their respective totals. Missing
API usage stays unreported rather than being estimated. Construction tokens
exclude skill-loader checks, which make no model calls.

Publication is accepted only when the builder reports success, the request and
review record match, the skill checksum matches its decision record, and the
skill loads through the existing Base Agent loader. A `base_only` outcome is a
valid documented policy decision and must not gain a fabricated placeholder
skill. Provisional releases retain their native warnings and limitations.

These checks do not establish scientific correctness or performance on the
held-out benchmark. This batch does not execute the nine agents' 45 questions.

## Summarize

After completion:

```bash
python 'Agent-builder/Agent Builder/summarize_build_batch.py' \
  --run-dir Agent-builder/Benchmark/Temp/data/agent_build_batches/20261112T155111Z_9032c306
```

This creates `RESULTS.md` and `summary.json` with release links, policy modes,
provisional flags, per-build token usage and elapsed times. It also links the
existing Cartography release when its preservation record is present.

Offline queue and accounting checks:

```bash
python -m unittest discover -s 'Agent-builder/Agent Builder' -p test_build_remaining_agents.py -v
python -m unittest discover -s 'Agent-builder/Agent Builder' -p test_pilot_build.py -v
```

The queue test runs nine fake subprocesses to check the three-worker bound,
continued execution after one failure and credential redaction. It makes no
model or research calls.
