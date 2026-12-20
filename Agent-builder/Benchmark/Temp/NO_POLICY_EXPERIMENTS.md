# Automated no-policy specialist evaluation

This condition evaluates the ten frozen no-policy skills built in `20261113T192929Z_bd63d283` against the exact 50 prompts from the prior automated evaluations. The previous `combined_summary.json` selects the completed archived prompt for each question, including successful retries. All supplied input-file hashes must match the earlier evaluation before launch.

Cartography Q04's current benchmark prompt differs from its previous automated prompt. The archived prompt is used for this condition to preserve the requested comparison; the current benchmark question is not edited. All archived prompts are used verbatim, not just Q04. Prior responses are used only for integrity metadata outside the model; responses and other conditions are absent from the generated-code sandbox.

Run from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python -u \
  'Agent-builder/Benchmark/Temp/run_no_policy_experiments.py' \
  --build-batch 'Agent-builder/Benchmark/Temp/data/no_policy_agent_build_batches/20261113T192929Z_bd63d283' \
  --workers 10
```

The queue runs at most ten separate question subprocesses. Each uses the unchanged Base Agent, the matching frozen no-policy skill, `gpt-6-luna`, **medium reasoning**, and **100 model steps**, with experience memory disabled and a two-hour timeout per question. Original policy-guided evaluations used high reasoning; both construction and evaluation reasoning therefore differ across these conditions. No inference about policy effects alone follows from an unadjusted comparison.

Outputs are under `Benchmark/<specialty>/Question_XX/Automated No-Policy Specilized Agent/<run-id>/`. Completed responses are `response.md`; generated files are under `artifacts/workspace/`; API receipts, token totals and integrity checks are under `artifacts/`. `partial_response.md` is retained for a step-limit exit rather than counted as a final response. Manual and previous automated folders are preserved.

The central `Benchmark/Temp/no_policy_experiment_runs/<run-id>/` contains frozen releases, source hashes, per-question status and a comparison manifest. Missing API usage remains unknown. Cached input and reasoning output are already included within input/output token totals. Incomplete model-stream usage is included if the API reports it, even if native completed-response counters exclude it.

After completion:

```bash
/bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python \
  'Agent-builder/Benchmark/Temp/summarize_no_policy_experiments.py' --run <run-id>
```

Execution completion is not a scientific correctness grade. Review outputs and limitations before assigning scores. Generated results are trackable; credentials and disposable caches remain ignored.

Offline scheduler test:

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python \
  -m unittest discover -s 'Agent-builder/Benchmark/Temp' -p test_no_policy_experiments.py -v
```
