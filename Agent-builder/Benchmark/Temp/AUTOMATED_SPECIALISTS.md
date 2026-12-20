# Automated specialist evaluation

The nine published releases in build batch `20261112T155111Z_9032c306` are evaluated on five questions each. The five previously completed Cartography evaluations (`20261112T153053Z_09301391`) are preserved rather than rerun.

Run using the `gis_skill_builder` interpreter:

```sh
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python -u run_automated_specialists.py --build-batch data/agent_build_batches/20261112T155111Z_9032c306 --workers 10
```

The queue schedules 45 independent question subprocesses with at most ten active. Each receives the corresponding frozen builder skill and unchanged question, isolated copied inputs, no experience memory, and an explicit maximum of 100 model steps. For new runs: model `gpt-6-luna`, reasoning `medium`. The archived evaluations used `high`; they have not been rerun. A per-question 7200-second timeout prevents a stalled process from blocking the queue indefinitely. Skills are verified against their publication checksums before execution and frozen in the central run folder. No rebuilding occurs during evaluation.

Per-question outputs are stored under `Benchmark/<specialty>/Question_XX/Automated Specilized Agent/<run-id>/`. `response.md` contains completed responses; generated files are under `artifacts/workspace/`. `artifacts/usage.json` and per-call `events.jsonl` preserve API token accounting. A step-limit response is retained as `artifacts/partial_response.md`, not counted as a completed final answer. All run statuses, limits and input hashes are retained in the central `automated_experiment_runs/<run-id>/status.json`. Token receipts include repeated context; cached input and reasoning output are subsets, not additional tokens.

After completion:

```sh
/bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python summarize_automated_specialists.py --run <run-id>
```

Publication, execution completion and loading checks do not grade scientific correctness. Provisional flags and source limitations remain in each frozen construction decision record.
