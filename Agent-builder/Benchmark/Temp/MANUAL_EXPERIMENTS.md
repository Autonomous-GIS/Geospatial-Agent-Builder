# Manual specialized-agent experiments

The runner invokes the ten existing scripts in `Specialized Agents`, without
changing their prompts or scientific safeguards. It passes each question's exact
`question.txt` and limits discovery to that question's `inputs/` directory.
No feasibility-review records or other questions are supplied to the agents.

There are **ten workers**, one per specialty. Each worker runs that specialty's
five questions sequentially in separate subprocesses. This starts one question
for every specialty concurrently and prevents two questions from the same
specialty sharing process state. A failed question is recorded; its worker
continues with the next question. Failed questions are not automatically retried.

## Environment and launch

Use the existing conda prefix:

```bash
conda activate /bigdata/s0/abk6234/conda_envs/gis_skill_builder
cd /bigdata/s0/abk6234/Agent-Maker
python Agent-builder/Benchmark/Temp/run_manual_experiments.py --model YOUR_MODEL_ID
```

The runner requires an explicit model ID and never substitutes another model.
New runs explicitly request medium reasoning effort. Archived runs recorded the agent/model default; this does not establish their effective effort. The OpenAI key
is loaded from the process environment or the project `.env` using `dotenv`;
it is never copied into invocation records. Outputs and log streams redact API
keys. Each subprocess uses the runner's Python interpreter; the runner records
its executable and conda prefix. BLAS/OpenMP thread counts are limited to one
per process to avoid ten workers each starting many compute threads.

The environment was checked with all ten agents' `--help` entry points. The
missing `fastapi` dependency was installed into `gis_skill_builder`. Native
agent behavior is otherwise unchanged except for the Hydrology API schema fix
documented below. No privacy policy, authorized steward,
hazard timestamps or source metadata are fabricated to bypass blocked tools.

Plan without running an agent or making an API call:

```bash
python Agent-builder/Benchmark/Temp/run_manual_experiments.py --model YOUR_MODEL_ID --dry-run
```

Each question has a 3,600-second default process timeout, configurable with
`--timeout SECONDS`. Original agents retain their own tool-turn/token budgets.
API/model errors are recorded as failures, without silently changing models.

## Output layout

The folder spelling follows the requested example, `Manual Specilized Agent`.
Every experiment gets a unique timestamped run ID; previous results are preserved.

```text
Benchmark/Cartography/Question_01/
  question.txt
  inputs/
  Manual Specilized Agent/
    <run_id>/
      question.txt        # exact prompt snapshot
      invocation.json     # model, command, interpreter and source/input hashes
      stdout.log          # CLI output, streamed while running
      stderr.log          # diagnostics, streamed while running
      response.md         # printed final response when process exits normally
      result.json         # exit status, duration, integrity checks, artifact list
      artifacts/          # original agent's own run directory and generated files
```

All fifty questions follow this pattern. A failed/timed-out process keeps its
logs and partial artifacts but does not create a `response.md` implying a final
answer. A process that exits normally may still produce a blocked or incomplete
scientific response; **process completion is not a solved-question label**.
`question_solved` remains null for independent review.

Central progress records are under:

```text
Benchmark/Temp/manual_experiment_runs/<run_id>/
  status.json        # atomic progress snapshot, runner PID and all task records
  events.jsonl       # task status events
```

The live `status.json` lists each question's output directory and subprocess
PID. To stop a running experiment gracefully, send SIGTERM to its `runner_pid`;
the runner terminates active question process groups and marks remaining
questions as cancelled. A subsequent invocation creates a new experiment; it
does not silently overwrite results or resume/duplicate an old experiment.

Use repeatable `--task Specialty/Question_XX` arguments for an exact question
subset. These questions run independently with up to `--workers 10` concurrent
processes, even when several use the same specialty. All output directories
remain isolated. `--task` and `--specialty` selections are mutually exclusive.

Following the user's requested increase, all ten agent source turn limits are
now **100**. The separate tool-call caps are unchanged. Attempt metadata records
the actual turn-limit constant read from its agent script. The targeted rerun
`20261112T142304Z_8ab56671` contains only the ten earlier turn-budget failures;
the forty earlier final responses are preserved rather than rerun.

All ten targeted reruns returned final responses with the 100-turn setting.
The combined results now contain fifty final responses. To rebuild the current
index, include all three runs in order:

```bash
python Agent-builder/Benchmark/Temp/summarize_manual_experiments.py \
  --run 20261112T140908Z_167c5a6d \
  --run 20261112T141053Z_c39e48a8 \
  --run 20261112T142304Z_8ab56671
```

The latest rerun's `output_verification.json` verifies ten concurrent attempts,
ten new final responses, preservation of all 427 files associated with the
earlier forty responses, and unchanged questions and inputs. Scientific task
success is still left for independent evaluation.

Generated experiment outputs are ignored by Git. Runner source and this guide
remain ordinary reviewable repository files. Input files and original agent
scripts are hashed before and after each question, without editing them.

To rerun only one specialty in a separate preserved attempt, add
`--specialty Hydrology` (repeatable for multiple specialties). A selected run has
one worker and five questions per selected specialty; the default remains ten
workers and fifty questions. The runner never retries failed questions silently.

## Hydrology API compatibility fix in the first experiment

The initial run `20261112T140908Z_167c5a6d` attempted all fifty questions. Its
five Hydrology invocations failed before a model answer because the API rejected
`prepare_engineering_model`'s tool schema. That schema declared arbitrary arrays
without item schemas and free-form nested objects under strict mode.

The repair preserves the existing dictionary arguments and Python-side guards,
represents their values as general JSON, and explicitly uses `strict=False` for
that single free-form manifest tool. All other Hydrology tools remain strict.
This follows the [official function-calling schema rules](https://developers.openai.com/api/docs/guides/function-calling#strict-mode).
No hydrologic calculations, data, questions, turn budgets or authority checks
were changed. The original failures remain in their question output folders.

The separate run `20261112T141053Z_c39e48a8` retries only those five Hydrology
questions with the corrected schema and recorded source hashes. Model-turn/tool
budget failures and data-related blocked responses elsewhere are retained as
experimental outcomes; they are not bypassed or automatically rerun.

Build a consolidated index, selecting the later Hydrology attempts while
preserving all fifty-five attempt records:

```bash
python Agent-builder/Benchmark/Temp/summarize_manual_experiments.py \
  --run 20261112T140908Z_167c5a6d --run 20261112T141053Z_c39e48a8
```

The first run's central directory contains `RESULTS.md`, `combined_summary.json`,
`environment.json`, `output_verification.json` and the exact Hydrology source
patch. The completed batch produced forty final responses and ten model-turn
budget failures. These counts describe execution, not scientific correctness.

## Offline runner checks

```bash
python Agent-builder/Benchmark/Temp/test_run_manual_experiments.py
```

These tests run fifty tiny fake CLI subprocesses in a temporary directory to
check concurrency bounds, failure isolation, output preservation, key redaction
and timeout handling. They do not run specialized agents or call an API.

The separate feasibility review documents current data/agent capability gaps.
An experiment records those behaviors rather than repairing the scientific
inputs, extending agent tools, or manufacturing successful results.
