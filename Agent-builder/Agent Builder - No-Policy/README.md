# GIS Agent Builder — No-Policy Baseline

This version builds specialized GIS agents **without** the 30 empirical allocation policies or the curated GIScience problem-solving foundation of the policy-guided builder. The LLM independently identifies responsibilities and selects what knowledge to research and include.

It keeps the same Base Agent, research providers (OpenAlex, GitHub, GIS Stack Exchange, web), research library, tool/LLM runtime, skill delivery mechanism, and construction limits. The original policy-guided builder is unchanged.

## Files

- `builder.py`: LLM-led planning, evidence collection, skill drafting, review, local publication
- `INSTRUCTIONS.md`: general baseline construction instructions; no empirical policies or curated GIScience foundation
- `research.py`: original evidence research and verification interface (unchanged)
- `test_builder.py`: offline regression tests of the baseline
- `requirements.txt`: unchanged runtime dependencies

There is no `policies.json` in this baseline.

## Run

```bash
pip install -r 'Agent-builder/Agent Builder - No-Policy/requirements.txt'
python 'Agent-builder/Agent Builder - No-Policy/builder.py' \
  'Build an agent for spatial healthcare accessibility' \
  --output ./generated/no-policy-health-access
```

Configure `OPENAI_API_KEY` and credentials for the Base Agent's search providers before building. Keep all tokens outside Git.

Run the resulting agent using the unchanged Base Agent:

```bash
python 'Agent-builder/Base agent/general_agent.py' --skill ./generated/no-policy-health-access/SKILL.md
```

Construction outputs and research workspace are written locally and can be tracked in Git; credentials and disposable caches are ignored. `decision_record.json` records the agent responsibilities, selection justification, research attempts, source evidence, and review. No future benchmark task data should be supplied during construction.

## Same-request ten-agent batch

See [BUILD_BATCHES.md](BUILD_BATCHES.md) for the prepared ten-agent experiment, three-worker scheduling, 100-step limit, token accounting, dry-run, and launch command. Construction uses this no-policy builder; it does not import the original policy-guided builder or its pilot.

## Offline checks

```bash
python -m unittest discover -s 'Agent-builder/Agent Builder - No-Policy' -p 'test_builder.py' -v
```

For a controlled comparison, use the same model, tool access, construction budget, agent request, Base Agent, and unseen evaluation questions in both conditions. This baseline does not deliberately include the original empirical policy matrix, reusable policy modules, or curated domain problem-solving instructions. It is *not* guaranteed to produce worse agents.
