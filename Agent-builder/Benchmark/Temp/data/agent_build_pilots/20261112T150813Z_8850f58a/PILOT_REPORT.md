# Cartography builder pilot

**Published locally and passed the synthetic functional smoke test.** The release remains provisional.

## Build configuration

- Request: `Build a GIS agent specializing in Cartography.`
- Model: `gpt-6-luna`; reasoning effort: `high`.
- Maximum steps: 100 for construction and 100 for the loaded specialist.
- Environment: `/bigdata/s0/abk6234/conda_envs/gis_skill_builder`.
- No benchmark questions, data or manual-agent answers were supplied to the builder.

## Measured API token usage

| Phase | API calls | Input tokens | Output tokens | Total tokens | Cached input (included) | Reasoning output (included) | Runtime (seconds) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Build | 28 | 425,114 | 12,588 | 437,702 | 390,666 | 3,725 | 168.3 |
| Synthetic test | 10 | 112,386 | 6,490 | 118,876 | 93,045 | 2,096 | 91.2 |
| Combined | 38 | 537,500 | 19,078 | 556,578 | 483,711 | 5,821 | 259.6 |

These are API-reported usage values, not character/tokenizer estimates. Input totals include repeated conversation history across requests. Cached tokens are a subset of input usage; reasoning tokens are a subset of output usage and are not added again. See the [official API usage documentation](https://developers.openai.com/api/docs/guides/reasoning#managing-the-context-window). All 38 response IDs are unique, every request has a usage receipt, and both native agent counters match the receipt sums.

## Functional check

The built skill was loaded into the existing Base Agent with isolated Python execution. It produced a map, CSV and brief from six new synthetic zones. An independent check verified the percentages (30%, 80%, 0%, undefined, unknown, 50%), preserved zero, and kept missing observations and a zero denominator undefined. The final PNG was visually inspected: labels, percent legend, distinct missing-data patterns and schematic-geography note are legible.

This checks construction, skill loading, calculation and file generation. It does not establish performance on the five held-out Cartography questions or general scientific validity.

## Provisional-release limitations

- Provisional: research support is narrower than the full cartography scope. Two scholarly sources were read and accepted, and both focus specifically on choropleth design or interpretation; they do not validate every map type or all visual-design recommendations.
- The web search provider was unavailable due to missing API configuration, and GitHub search was unavailable due to an HTTP 401. No claim of comprehensive literature review or independent scientific validation is made.
- The skill is specialist reasoning guidance, not a guarantee that a particular map or cartographic decision is scientifically valid; the correct choices depend on the mapped construct, audience, geographic support, and purpose.

The native build review also warned that the specialist skill is long. Two scholarly sources were accepted; source quality and breadth are not established merely by the count.

## Files

- [Generated SKILL.md](release/SKILL.md)
- [Decision record](release/decision_record.json)
- [Build token receipts](builder_events.jsonl) and [build totals](builder_usage.json)
- [Synthetic-test token receipts](smoke_events.jsonl) and [test totals](smoke_usage.json)
- [Specialist final response](smoke_response.md)
- [Map](smoke/workspace/coverage_map.png), [CSV](smoke/workspace/coverage.csv), [brief](smoke/workspace/brief.md)
- [Numerical test checks](smoke_validation.json) and [independent verification](pilot_verification.json)

Generated artifacts remain local in this ignored pilot folder; no live build artifacts were pushed to GitHub.
