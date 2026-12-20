# Builder-generated Cartography evaluation

This evaluates the frozen skill built by the pilot construction request
`Build a GIS agent specializing in Cartography.` The skill is loaded into the
existing Base Agent; the manual Cartography Python agent is not used.

The skill remains provisional. Execution outcomes and token usage are recorded;
scientific correctness is left for independent review.

## Run

```bash
conda activate /bigdata/s0/abk6234/conda_envs/gis_skill_builder
cd /bigdata/s0/abk6234/Agent-Maker
python Agent-builder/Benchmark/Temp/run_automated_cartography.py \
  --skill Agent-builder/Benchmark/Temp/data/agent_build_pilots/20261112T150813Z_8850f58a/release/SKILL.md \
  --workers 5
```

Use `--dry-run` to inspect the plan without agent/API calls. Every invocation
gets a new run ID and preserves previous results. The supplied decision record
and skill checksum must match the published build.

The five questions run concurrently, in separate processes, with
`gpt-6-luna`, medium reasoning effort for new runs (high in the archived run), a 100-turn maximum and experience memory
disabled. The default process timeout is 3,600 seconds per question, adjustable
with `--timeout`. Source question text is passed unchanged.

Each question's input files are copied without modification into a private
runtime, then mounted read-only by the existing Base Agent's bubblewrap
sandbox. Only that question's data, the frozen skill, runtime libraries and a
writable workspace are exposed to generated Python. Other question packages,
manual responses, builder research, and pilot-test answers are absent.

## Per-question output

```text
Benchmark/Cartography/Question_01/
  Automated Specilized Agent/
    <run_id>/
      response.md
      stdout.log
      stderr.log
      question.txt
      invocation.json
      result.json
      artifacts/
        evaluation_config.json
        agent_result.json
        events.jsonl
        usage.json
        skills/cartography/SKILL.md
        data/                         # unchanged copies of supplied inputs
        workspace/                    # generated maps, tables and briefs
          _executed/                  # generated Python and stdout/stderr
```

`response.md` is saved only after normal execution with a final answer. Failed
or turn-limited attempts retain logs, token receipts and partial artifacts;
`question_solved` is not inferred from process completion.

Token usage comes from completed API usage receipts and is checked against the
Base Agent's native counters. Cached input and reasoning output are included
in the corresponding input/output totals, not added again. If any request lacks
reported usage, complete totals are left null and known usage remains available.
The original build and synthetic smoke-test tokens are excluded from evaluation.
Request prompts and private reasoning are not saved in the usage receipts.

## Progress and final index

The central directory is
`Benchmark/Temp/automated_experiment_runs/<run_id>/`. `status.json` records live
task states and process IDs; `events.jsonl` records status changes. On completion:

```bash
python Agent-builder/Benchmark/Temp/summarize_automated_cartography.py \
  --run 20261112T153053Z_09301391
```

This produces `RESULTS.md` and `summary.json`, linking each response and output
workspace and reporting per-question tokens and duration. Native logs and
artifacts remain in their question folders. Outputs are ignored by Git until
explicit publication is requested.
