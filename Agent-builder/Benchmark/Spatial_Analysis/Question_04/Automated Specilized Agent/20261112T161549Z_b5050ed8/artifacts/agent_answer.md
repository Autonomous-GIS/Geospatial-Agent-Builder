## Comparison

**Summary A agrees exactly with an independent count of the supplied school records by NTA; Summary B is higher.**

| Measure | Summary A | Summary B | Recount from records |
|---|---:|---:|---:|
| Total across 69 NTAs | 600 | 656 | 600 |
| NTAs above the recount | 0 | 56 | — |

In each of the **56 NTAs with at least one record**, B is exactly **one higher** than A and the recount. The other 13 NTAs have no records and the summaries agree at zero. B therefore exceeds the supplied record count by 56, or about 9.3%.

## Checks and interpretation

I counted each school record once, assigning its point to the NTA polygon that strictly contains it. The supplied file has 600 records with unique ATS identifiers. Each point falls strictly within exactly one of the 69 valid NTA polygons—none is outside, on a boundary, or in multiple polygons. The summaries use the same NTA identifiers, and their geometries match the boundary geometries within coordinate precision. These checks do not support boundary assignment as the source of the count difference.

This is a **record/ATS count**, not a de-duplicated building count: `Building_C` has 427 distinct codes among the 600 records. A building-based comparison would require a defined de-duplication rule. The school records also have no observation-date field, so this comparison establishes agreement with the supplied snapshot, not inventory completeness or temporal alignment with another source.

## What cannot be concluded

The pattern establishes B’s numerical excess, but not its cause. The files do not include processing logs, intermediate join results, source-version details, or selection rules. A duplicate join, a different snapshot, or another counting rule could be investigated with those records, but none is established by the supplied evidence.

The full 69-neighborhood comparison is in `Workspace/school_neighborhood_reconciliation.csv`; the task record is in `Workspace/skill_task_state.json`.
