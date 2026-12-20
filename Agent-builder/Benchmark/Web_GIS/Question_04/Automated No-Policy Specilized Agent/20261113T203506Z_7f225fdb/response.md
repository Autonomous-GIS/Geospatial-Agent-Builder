## Reconciled result

The **map-export snapshot is an exact subset** of the supplied feature-service snapshot:

- Feature-service snapshot: **120** records.
- Map-export snapshot: **106** records.
- Shared records: **106**; all have identical properties and geometries when matched by unique `ATS` and cross-checked by `web_id`.
- Present only in the feature-service snapshot: **14**; present only in the map export: **0**.

I retained the 14 feature-service-only records and kept each shared record once, producing a corrected collection of **120 records**. The 14 missing `ATS` values are `13K003`, `13K067`, `13K287`, `13K439`, `13K616`, `14K018`, `14K120`, `14K318`, `14K488`, `15K001`, `15K058`, `15K146`, `15K423`, and `15K463`. The omitted `web_id` values follow a regular pattern in these snapshots, but that pattern does not establish why the records are absent from the map export; I have not inferred a cause. `Building_C` is not unique, so it is not a suitable deduplication key.

## Corrected explorer and data

- `Workspace/corrected_local_explorer.html` — standalone local explorer with search, a selectable point map, and a searchable record list. It has no external URL references or basemap.
- `Workspace/corrected_schools.geojson` — reconciled 120-feature dataset.
- `Workspace/school_reconciliation_audit.csv` — record-level list of the 14 omissions.
- `Workspace/reconciliation_manifest.json` — method, counts, assumptions, and input hashes.
- `Workspace/skill_task_state.json` — work and validation record.

The corrected GeoJSON and the explorer’s embedded records were checked against the supplied snapshots; the feature count, key uniqueness, shared-record equality, and coordinate-attribute consistency checks passed. The coordinates are treated as longitude/latitude based on their order and agreement with the supplied attributes; the snapshots do not explicitly declare a CRS or date. This is a reconciliation of the supplied snapshots, not an independent check of current school status. The explorer’s interactive behavior was **not** smoke-tested in a browser: the available Firefox launcher required an unavailable snap package.
