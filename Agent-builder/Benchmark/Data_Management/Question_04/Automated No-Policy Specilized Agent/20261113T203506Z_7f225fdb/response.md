The figures count different units in the supplied table:

| Reported total | What the supplied records verify | What it supports |
|---|---|---|
| **10,030** (summary B) | 10,030 rows and 10,030 distinct `uid` values in `facilities_brooklyn.csv`. | A count of facility records, not necessarily physical locations. |
| **4,188** (summary A) | Exactly 4,188 distinct `bin` values **when `0` is included**. | This is consistent with counting distinct BIN values, but the summary gives no method, so that explanation is not proven. |

There are **4,187 distinct nonzero BIN values**. Of the 10,030 records, **1,564 have `bin = 0`**. Among records with nonzero BIN values, 1,736 such values occur on multiple records, covering 6,015 records. Thus, the row count and distinct-BIN count differ substantially because multiple facility records can share a BIN.

The records without a nonzero BIN cannot be reconciled into physical locations from the supplied evidence alone. They have **1,313 distinct coordinate pairs**, including `(0, 0)` for 148 records. Coordinates do not resolve the count: some nonzero-BIN records also have multiple exact coordinate pairs, and multiple facility records can share coordinates. The files provide no rule for deciding when records or points represent the same physical site. They also do not define whether `0` means missing, not applicable, or something else.

**Defensible account:** report **10,030 facility records** and **4,187 distinct nonzero BIN values** as separate measures; do not present either as a verified count of physical locations. A single site count requires a documented site definition and an authoritative location key or agreed aggregation rules, especially for the records with `bin = 0`. The supplied files also lack date/version and counting-method metadata, so the totals cannot be tied to a documented inventory snapshot.

The supporting work record is at `Workspace/skill_task_state.json`.
