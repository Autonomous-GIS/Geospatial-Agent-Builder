# Reconciled Brooklyn School Explorer

## Open locally
Open `brooklyn_school_explorer.html` in a modern browser. It is self-contained, embeds the reconciled records, and makes no network requests. The coordinate plot is not a street basemap.

## Reconciliation
The supplied snapshots contain 120 feature-service records and 106 map-export records. Matched by `ATS` and cross-checked with `web_id`, all 106 shared records have identical property values and point geometries. There are 14 feature-service-snapshot-only records and no map-export-only records. The union therefore contains 120 records; each has source-presence flags and a reconciliation status. No shared values were changed. The regular pattern in omitted `web_id` suffixes (0, 9, ..., 117) is only an observed pattern and is not evidence of why the records are absent from the map export.

`ATS` is unique within each supplied snapshot and suitable for this file-to-file match. `Building_C` is not a unique school-record key: multiple ATS records share it, and exact coordinates also repeat. The output keeps each record; it does not deduplicate or jitter.

## Files
- `brooklyn_school_explorer.html` — local interactive explorer, with search, Geographic-code and snapshot-presence filters, accessible record list, and grouped coincident points.
- `reconciled_school_records.geojson` — 120-record union with `in_feature_service_snapshot`, `in_map_export_snapshot`, and `snapshot_reconciliation` properties.
- `school_snapshot_crosswalk.csv` — compact tabular crosswalk and record flags.
- `reconciliation_report.json` — counts, identifier/geometry checks, the unmatched records and limits.

## Limits
The snapshots have no observation/update dates or explicit CRS metadata, and no independent authoritative register or live service metadata was supplied. The comparison cannot establish currentness, real-world completeness, or which source is authoritative. The explorer displays supplied longitude/latitude values using a local equirectangular plotting approximation and is not for distance/area measurement. `Geographic` codes are left uninterpreted.
