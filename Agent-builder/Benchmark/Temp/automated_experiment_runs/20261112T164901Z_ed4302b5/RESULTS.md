# Automated specialists: remaining 45-question evaluation

1 questions; 1 saved final responses; 1 concurrent workers.

Condition: the existing Base Agent loaded with the corresponding frozen specialty skill published by the Agent Builder. Model: `gpt-6-luna`; reasoning: `high`; maximum turns: 100 per question. Experience memory is disabled.

Each subprocess receives only its exact question, copied supplied inputs mounted read-only, and the same frozen skill. Manual outputs, other question packages and pilot-test answers are absent from the Python sandbox. The skill was not rebuilt or changed after evaluation began.

**Execution completion is not a scientific success grade.** Responses can include qualifications, blocked work or incomplete scientific conclusions. The skill remains subject to the limitations in its construction decision. No reference answers were supplied or used for grading.

| Question | Process outcome | Response | Generated files | Input tokens | Output tokens | Total tokens | Seconds |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| Public_Health/Question_03 | process_completed | [Response](../../../Public_Health/Question_03/Automated%20Specilized%20Agent/20261112T164901Z_ed4302b5/response.md) | [Files](../../../Public_Health/Question_03/Automated%20Specilized%20Agent/20261112T164901Z_ed4302b5/artifacts/workspace) | 909,688 | 35,037 | 944,725 | 385.7 |

Total evaluation usage: **909,688 input + 35,037 output = 944,725 tokens**, across 24 API requests.

Cached input tokens (836,153) and reasoning output tokens (21,960) are included in those totals, not added again. Token counts come from API usage receipts; repeated history is included. The original construction and synthetic pilot-test usage is excluded.

[Full summary and token receipts](summary.json). Each question folder also contains its stdout/stderr logs, invocation metadata, result.json, per-call events, usage.json, copied skill, and native generated files.

The five previously completed Cartography evaluations were preserved: [Cartography results](../20261112T153053Z_09301391/RESULTS.md).
