# Nine-specialist Agent Builder batch

9 requested builds; 9 published releases; 3 concurrent build workers.

Model: `gpt-6-luna`; reasoning effort: `high`; maximum construction steps: 100. Each builder received only its canonical one-sentence specialty request. Questions, source datasets, manual answers and automated evaluation results were withheld.

Every published release was checked against its request, native review result and skill checksum. Specialist skills were loaded through the Base Agent’s skill loader without making additional model calls. A base-only allocation is retained as a documented policy decision rather than manufacturing a placeholder skill.

**Publication and loading checks are not scientific performance validation.** Provisional flags and limitations remain in each decision record.

| Specialty | Build status | Release | Provisional | Input tokens | Output tokens | Total tokens | Seconds |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| GIS Data Management | published | [SKILL.md](agents/gis_data_management/release/SKILL.md) | True | 714,459 | 14,776 | 729,235 | 219.6 |
| Spatial Analysis | published | [SKILL.md](agents/spatial_analysis/release/SKILL.md) | True | 523,484 | 9,232 | 532,716 | 304.6 |
| Spatial Modeling | published | [SKILL.md](agents/spatial_modeling/release/SKILL.md) | True | 803,901 | 16,455 | 820,356 | 253.6 |
| Web GIS | published | [SKILL.md](agents/web_gis/release/SKILL.md) | False | 741,705 | 13,051 | 754,756 | 196.1 |
| Urban Planning | published | [SKILL.md](agents/urban_planning/release/SKILL.md) | True | 872,429 | 13,074 | 885,503 | 209.6 |
| Hydrology | published | [SKILL.md](agents/hydrology/release/SKILL.md) | True | 665,197 | 15,058 | 680,255 | 268.1 |
| Environmental Science | published | [SKILL.md](agents/environmental_science/release/SKILL.md) | True | 489,477 | 11,982 | 501,459 | 192.6 |
| Public Health | published | [SKILL.md](agents/public_health/release/SKILL.md) | True | 624,539 | 11,124 | 635,663 | 202.1 |
| Disaster Management | published | [SKILL.md](agents/disaster_management/release/SKILL.md) | True | 839,306 | 16,117 | 855,423 | 233.6 |

Total construction usage: **6,274,497 input + 120,869 output = 6,395,366 tokens**, across 309 API calls.

Cached input and reasoning output are subsets of those counts, not extra tokens. The existing Cartography build and its evaluations are excluded from this batch usage.

## Existing Cartography specialist

The previously built Cartography release was preserved and excluded from the queue: [SKILL.md](../../agent_build_pilots/20261112T150813Z_8850f58a/release/SKILL.md) · [decision record](../../agent_build_pilots/20261112T150813Z_8850f58a/release/decision_record.json).

Per-agent folders retain `request.txt`, `release/`, `research/`, `events.jsonl`, `usage.json`, `build_result.json`, `verification.json` and `status.json`. The batch `logs/` folder retains stdout/stderr and invocations.

[Full build and token summary](summary.json). Generated releases remain local.
