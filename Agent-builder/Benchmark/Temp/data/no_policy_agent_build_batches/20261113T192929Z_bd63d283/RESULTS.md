# Ten-specialist no-policy Agent Builder batch

10 requested builds; 10 published releases; 3 concurrent build workers.

Model: `gpt-6-luna`; reasoning effort: `medium`; maximum construction steps: 100. Builder: independent no-policy baseline, without the empirical policy catalog or curated GIScience foundation. Each builder received only its canonical one-sentence specialty request. Questions, source datasets, manual answers and automated evaluation results were withheld.

Every published release was checked against its request, native review result and skill checksum. Specialist skills were loaded through the Base Agent’s skill loader without making additional model calls. A base-only allocation is retained as a documented policy decision rather than manufacturing a placeholder skill.

**Publication and loading checks are not scientific performance validation.** Provisional flags and limitations remain in each decision record.

| Specialty | Build status | Release | Provisional | Input tokens | Output tokens | Total tokens | Seconds |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Cartography | published | [SKILL.md](agents/cartography/release/SKILL.md) | False | 99,261 | 2,641 | 101,902 | 52.5 |
| GIS Data Management | published | [SKILL.md](agents/gis_data_management/release/SKILL.md) | True | 288,521 | 5,971 | 294,492 | 126.1 |
| Spatial Analysis | published | [SKILL.md](agents/spatial_analysis/release/SKILL.md) | True | 310,632 | 7,326 | 317,958 | 104.0 |
| Spatial Modeling | published | [SKILL.md](agents/spatial_modeling/release/SKILL.md) | True | 203,363 | 6,213 | 209,576 | 72.5 |
| Web GIS | published | [SKILL.md](agents/web_gis/release/SKILL.md) | True | 160,402 | 5,785 | 166,187 | 59.5 |
| Urban Planning | published | [SKILL.md](agents/urban_planning/release/SKILL.md) | False | 362,018 | 7,023 | 369,041 | 94.5 |
| Hydrology | published | [SKILL.md](agents/hydrology/release/SKILL.md) | True | 344,501 | 6,938 | 351,439 | 93.0 |
| Environmental Science | published | [SKILL.md](agents/environmental_science/release/SKILL.md) | True | 252,949 | 5,913 | 258,862 | 90.0 |
| Public Health | published | [SKILL.md](agents/public_health/release/SKILL.md) | True | 188,985 | 4,673 | 193,658 | 74.5 |
| Disaster Management | published | [SKILL.md](agents/disaster_management/release/SKILL.md) | True | 125,491 | 4,800 | 130,291 | 61.5 |

Total construction usage: **2,336,123 input + 57,283 output = 2,393,406 tokens**, across 203 API calls.

Cached input and reasoning output are subsets of those counts, not extra tokens. The existing Cartography build and its evaluations are excluded from this batch usage.

Per-agent folders retain `request.txt`, `release/`, `research/`, `events.jsonl`, `usage.json`, `build_result.json`, `verification.json` and `status.json`. The batch `logs/` folder retains stdout/stderr and invocations.

[Full build and token summary](summary.json). Generated releases remain local.
