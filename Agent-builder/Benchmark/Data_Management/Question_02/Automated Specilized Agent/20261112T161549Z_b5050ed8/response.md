## Comparison

| Result | Count |
|---|---:|
| Snapshot A records | 10,030 |
| Snapshot B records | 1,433 |
| Shared `uid`s | 1,433 |
| Present only in A | 8,597 |
| Present only in B | 0 |
| Shared records with different field values | 0 |

Both files have 38 columns. The only schema difference is a header rename: **`facname` in A corresponds to `facility_name` in B**. Using exact, unique `uid` matches and comparing the other fields as strings, every shared record is identical after that rename. B is an exact subset of A in the supplied files.

Both inventories contain only Brooklyn records (`boro`/`city` = `BROOKLYN`; `borocode` = `3`). I also reopened the comparison outputs and verified that the 8,597 A-only rows preserve the source records and values, and that the record-status table’s row counts and source positions reconcile.

**Temporal caveat:** The files provide no dates, release identifiers, or extraction criteria. So 8,597 records are *absent from B*; the evidence does not establish that they were deleted later or explain why the inventories differ.

## Comparison files

Saved in `Workspace/`:

- `brooklyn_facility_comparison_report.md` — findings, method, and limitations.
- `brooklyn_facility_comparison_summary.json` — counts, validation results, and source hashes.
- `brooklyn_facility_record_status.csv` — status and source row position for each record.
- `brooklyn_facilities_only_in_snapshot_a.csv` — full A records absent from B.
- `brooklyn_facility_field_comparison.csv` — field-by-field results for shared records.
- `brooklyn_facility_counts_by_group.csv` — counts by facility group and presence status.

Source SHA-256: A `ce89c5a92b681f45f28f2aa729c10521f14d3b39a80d68ef31f63a668e28e907`; B `a4b0d043cee50324946f2d83e76bf249170bff0c6f903b60284ead9fb5228b78`.
