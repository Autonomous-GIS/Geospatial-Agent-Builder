## Comparison

I treated `facility_snapshot_a.csv` and `facility_snapshot_b.csv` as two supplied snapshots, not as dated versions; their metadata does not establish which is earlier.

| Measure | A | B | Comparison |
|---|---:|---:|---|
| Records | 10,030 | 1,433 | B has 8,597 fewer records |
| `uid` key | 10,030 unique, none null | 1,433 unique, none null | Key-based comparison: **1,433 IDs shared, 8,597 present only in A, 0 present only in B** |
| Fields | 38 | 38 | Same schema after normalizing one field name |

The schema difference is `facname` in A versus `facility_name` in B. I explicitly mapped both to `facility_name`; all other fields were mapped unchanged, with no unmapped fields or quarantine. After that normalization, the comparison found no added or removed fields.

**Important limit:** The available version-comparison result reports key and schema differences, not field-by-field value changes for matching `uid`s. So this establishes record-set overlap and the field-name difference, but does **not** establish that attributes or geometry for shared records are unchanged. Also, without confirmed chronology and documented `uid` semantics, “present only in A” should not be interpreted as confirmed deletions.

## Reproducibility and QA

Both originals were checksum-staged unchanged. Source checksums: A `ce89c5a92b681f45f28f2aa729c10521f14d3b39a80d68ef31f63a668e28e907`; B `a4b0d043cee50324946f2d83e76bf249170bff0c6f903b60284ead9fb5228b78`. Staging snapshots: `derived_dd2f232028b04c` (A) and `derived_0fa7e5beaad14f` (B). The aligned comparison used derived drafts `derived_8697a8c9427e4f` and `derived_3833030fbf4d45`; both passed output QA **with warnings** and no blocking failures.

Those warnings matter: custodian, license, valid time, and classification are unverified, and address fields were flagged for steward review. CRS/spatial-reference information is unavailable for these CSVs, so this is a record/schema comparison—not a spatial-validity comparison—and the files should not be promoted on this evidence alone.
