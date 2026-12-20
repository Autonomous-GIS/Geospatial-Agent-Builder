# Brooklyn facilities inventory comparison

## Result

| Measure | Snapshot A | Snapshot B / comparison |
|---|---:|---:|
| Records | 10,030 | 1,433 |
| Unique `uid` values | 10,030 | 1,433 |
| `uid` present in both | — | 1,433 |
| Present only in A | — | 8,597 |
| Present only in B | — | 0 |
| Shared records with changed attribute values | — | 0 |

**Interpretation:** B is an exact `uid` subset of A: all 1,433 B records match A on every shared attribute value. The sole schema difference is a field rename, `facname` (A) to `facility_name` (B). A has 8,597 records not found in B; B adds no records. Since there are no dates or version metadata, this is a set difference, not proof that those A-only records were deleted later or that B is a filtered release.

Both files contain only `BROOKLYN` in `boro`/`city` and `3` in `borocode`.

## Method and verification

- Read both CSVs with values retained as strings and empty cells represented as empty strings, preserving IDs, leading zeros, and source spellings.
- Matched on exact, unique, nonblank `uid`; no names, approximate geometry, or spatial proximity were used to infer identity.
- Compared all 38 aligned fields for all 1,433 matched IDs; mapped only `facname` ↔ `facility_name`. No trimming, casting, normalization, or other field aliases were applied.
- Verified unique keys, subset relation, and zero mismatches on shared records. Source SHA-256 values and byte sizes are in the JSON summary.

## Artifacts

- `brooklyn_facility_comparison_summary.json` — counts, hashes, comparison rules, validation and limitations.
- `brooklyn_facility_record_status.csv` — one status row per source record, with source CSV data-row positions.
- `brooklyn_facilities_only_in_snapshot_a.csv` — full source-A rows absent from B, preserving A's original schema.
- `brooklyn_facility_field_comparison.csv` — per-field comparison of shared records.
- `brooklyn_facility_counts_by_group.csv` — record counts by `facgroup` and presence status.

## Limits

The supplied files do not identify capture dates, release numbers, source authority, or extraction/filter criteria. Therefore no temporal direction or reason for the 8,597-record difference can be established. This is a tabular/key-and-attribute comparison; it does not validate facility truth/completeness, spatial reference metadata, coordinate accuracy, or geometry correctness.
