## Comparison

Both supplied CSVs contain Brooklyn records only. I compared them by `uid`; that field is nonblank and unique in each file. I matched the differently named facility-name fields—A’s `facname` to B’s `facility_name`—then compared all other field values for shared IDs.

| Result | Count |
|---|---:|
| Records in A | 10,030 |
| Records in B | 1,433 |
| `uid`s in both | 1,433 |
| Present only in A | 8,597 |
| Present only in B | 0 |
| Changed values among shared records | 0 |

**In short:** B is a strict subset of A by `uid`. The only schema difference is the field rename `facname` → `facility_name`. All values for the shared records matched exactly after accounting for that rename, including the stored geometry values.

The files contain no date or update field that establishes their chronology. So the 8,597 records should be described as **present only in A**, not necessarily as records removed from a newer version. Exact geometry-string equality also does not assess positional accuracy or CRS correctness.

## Detailed comparison files

- [Comparison summary](Workspace/comparison_summary.json)
- [Field-by-field comparison](Workspace/field_change_summary.csv)
- [Matched-record differences](Workspace/matched_record_field_differences.csv) — no differences found
- [Records present only in A](Workspace/records_only_in_A.csv)
- [Records present only in B](Workspace/records_only_in_B.csv) — empty
