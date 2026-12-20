import os,json,zipfile
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
readme='''# Reconciled Brooklyn School Explorer\n\n## Open locally\nOpen `brooklyn_school_explorer.html` in a modern browser. It is self-contained, embeds the reconciled records, and makes no network requests. The coordinate plot is not a street basemap.\n\n## Reconciliation\nThe supplied snapshots contain 120 feature-service records and 106 map-export records. Matched by `ATS` and cross-checked with `web_id`, all 106 shared records have identical property values and point geometries. There are 14 feature-service-snapshot-only records and no map-export-only records. The union therefore contains 120 records; each has source-presence flags and a reconciliation status. No shared values were changed. The regular pattern in omitted `web_id` suffixes (0, 9, ..., 117) is only an observed pattern and is not evidence of why the records are absent from the map export.\n\n`ATS` is unique within each supplied snapshot and suitable for this file-to-file match. `Building_C` is not a unique school-record key: multiple ATS records share it, and exact coordinates also repeat. The output keeps each record; it does not deduplicate or jitter.\n\n## Files\n- `brooklyn_school_explorer.html` — local interactive explorer, with search, Geographic-code and snapshot-presence filters, accessible record list, and grouped coincident points.\n- `reconciled_school_records.geojson` — 120-record union with `in_feature_service_snapshot`, `in_map_export_snapshot`, and `snapshot_reconciliation` properties.\n- `school_snapshot_crosswalk.csv` — compact tabular crosswalk and record flags.\n- `reconciliation_report.json` — counts, identifier/geometry checks, the unmatched records and limits.\n\n## Limits\nThe snapshots have no observation/update dates or explicit CRS metadata, and no independent authoritative register or live service metadata was supplied. The comparison cannot establish currentness, real-world completeness, or which source is authoritative. The explorer displays supplied longitude/latitude values using a local equirectangular plotting approximation and is not for distance/area measurement. `Geographic` codes are left uninterpreted.\n'''
(W/'README_reconciliation.txt').write_text(readme)
files=['brooklyn_school_explorer.html','reconciled_school_records.geojson','school_snapshot_crosswalk.csv','reconciliation_report.json','README_reconciliation.txt']
with zipfile.ZipFile(W/'brooklyn_school_explorer_bundle.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(W/f,arcname=f)
# update task state
state=json.load(open(W/'skill_task_state.json'))
state['verified_evidence']=[
 {'source':'data/web_service_features.geojson','observation':'120 features; ATS and web_id each unique; 120 Point geometries; 19 repeated Building_C groups and 19 repeated exact-coordinate groups.'},
 {'source':'data/web_map_features.geojson','observation':'106 features; ATS and web_id each unique; subset of service snapshot by ATS/web_id.'},
 {'source':'shared-record comparison','observation':'106 shared records; all properties and geometry objects are identical; zero map-only records; 14 feature-service-only records.'},
 {'source':'coordinate checks','observation':'Longitude/Latitude properties agree with geometry x/y within 1e-8 degrees across all 120 records; explicit CRS metadata absent.'}]
state['completed_operations']=[
 'Joined snapshots by ATS, cross-checked web_id, and compared every property and parsed geometry for matched records.',
 'Created union GeoJSON, source-presence crosswalk CSV, reconciliation report JSON, standalone local HTML explorer, README, and ZIP bundle.',
 'Read outputs back; checked record counts, presence flags, unique identifiers, Point geometry, coordinate-property consistency, shared-value equality, crosswalk count, and absence of external HTML resource URLs.',
 'Observed that omitted web_id numeric suffixes are 0, 9, ..., 117; recorded as a pattern only, not as a cause.']
state['validation_gates']={
 'identifier_uniqueness':'pass: ATS and web_id unique within each source snapshot; ATS-web_id pairing consistent across 106 matches.',
 'shared_attribute_geometry_equality':'pass: all 106 matched records equal in all properties and parsed geometry.',
 'record_union_and_presence_flags':'pass: 120 union = 106 both + 14 service-only + 0 map-only; validated on read-back.',
 'coordinate_property_geometry_consistency':'pass within 1e-8 degrees for all 120 records; source CRS remains unavailable.',
 'local_explorer_readback_and_no_external_dependencies':'pass for static checks: 120 embedded records and no http(s) asset references. Full browser runtime smoke test unavailable in this environment (no JS runtime; Firefox launcher requires unavailable snap).'}
state['unresolved_assumptions'] += ['A runtime interaction/accessibility test in a real browser was not possible in this environment; the HTML was validated statically and by read-back checks.']
state['next_action']='Deliver the local bundle and describe snapshot-level findings and limits; no further source-based reconciliation is possible without dates, service metadata or an independent registry.'
json.dump(state,open(W/'skill_task_state.json','w'),indent=2)
print('bundle', (W/'brooklyn_school_explorer_bundle.zip').stat().st_size, 'bytes; files',files)