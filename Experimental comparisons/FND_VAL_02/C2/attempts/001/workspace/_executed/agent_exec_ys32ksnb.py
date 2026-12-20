import os,json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# King County road–boundary audit

## Result

The audit compared each road recorded as King County (`county_geoid = 53033`) with the supplied Washington county polygons. Of **66,653** King-associated road records, **65,844 (98.79%)** have at least 99% of their mapped line length intersecting the King polygon, with at least 99% of the line covered by the supplied Washington county polygons and no more than 1% intersecting other counties. Overall, **24,109.6 km of 24,385.9 km (98.87%)** of the feature length intersects King County. These are spatial-consistency results, not a finding that any particular record is erroneous.

| Audit status | Records | Share | Meaning |
|---|---:|---:|---|
| `KING_ALIGNED` | 65,844 | 98.79% | Meets the explicit 99%/1% screening thresholds below. |
| `OTHER_COUNTY_DOMINANT` | 524 | 0.79% | A non-King county has materially more intersecting line length than King. |
| `PARTIAL_KING_OVERLAP` | 240 | 0.36% | Some King overlap, but not enough for `KING_ALIGNED`; no other county meets the dominant rule. |
| `NO_REFERENCE_OVERLAP` | 45 | 0.07% | No measurable overlap with the union of supplied Washington county polygons. |

In total, **809 records (1.21%)** did not meet the `KING_ALIGNED` screen. Separately, 586 records have less than half their line length in King, 515 have no measurable King-polygon overlap, and 122 have less than 99% of their line length covered by the union of the supplied county polygons. Such cases merit review in context; they are not confirmed data errors. Roads can cross county boundaries, lie along boundaries, extend into water, or differ from the boundary file because of source date/generalization or positional differences.

## Method and interpretation

- **Target population:** all source road features whose recorded `county_geoid` is `53033` (King County), not all Washington roads. The source layer contains 374,761 features; 66,653 are in this target population.
- **Reference:** the supplied `counties.geojson`, filtered to Washington (`STATEFP = 53`), with 39 county polygons including GEOID 53033. Both inputs declare EPSG:4326; county geometries were reported valid. The reference file has no source date/version metadata available here.
- **Measure:** each source LineString was intersected with each Washington county polygon. Lengths were measured in metres after projecting working copies to EPSG:32610 (UTM zone 10N); original source attributes and coordinates were not altered. County-union coverage is measured against the union to avoid double-counting shared boundaries. Per-county intersection values can still reflect shared-boundary contact.
- **Screening thresholds (chosen for this audit; not supplied business rules):** `KING_ALIGNED` requires at least 99% of the line length intersecting King, at least 99% covered by the county union, and summed non-King county intersections no more than 1% of line length. `OTHER_COUNTY_DOMINANT` means the largest non-King county intersection exceeds the King intersection by more than `max(1 m, 1% of line length)`. `PARTIAL_KING_OVERLAP` means more than 0.01 m intersects King but neither preceding rule applies. `NO_REFERENCE_OVERLAP` means no more than 0.01 m intersects the county union. These operational labels describe overlap, not validity under an authoritative road-data contract.
- `mapped_county_geoid` is the county with the largest individual intersection length; inspect `top_county_tie_count_1m_or_1pct` and `intersected_county_geoids` where county-boundary ties or multi-county intersections may make a single label ambiguous. The maximum is not an assignment to replace the recorded county.

## Deliverable and limitations

`road_boundary_audit.csv` contains every one of the 66,653 target records, all six original road attributes, a source-row locator, the original-CRS geometry serialized as `geometry_wkt`, intersection lengths/shares, candidate mapped counties, and the screening status. `LINEARID` is unique within this selected population. Read identifier fields as text when importing the CSV. The original GeoPackage and GeoJSON were left unchanged.

The source vintage and county-boundary vintage are unspecified, and no approved tolerance, boundary semantics, or road-segmentation rule was supplied. Therefore a partial or absent overlap may reflect valid county-crossing/border geometry, water/coastal extent, source-version differences, or a data problem. This audit does not adjudicate among those causes and does not establish thematic truth, geometry accuracy, or fitness for use. Investigate flagged features against the source steward/version and representative locations before correcting any county association.
'''
(ws/'audit_note.md').write_text(note)
state=json.loads((ws/'skill_task_state.json').read_text())
state['verified_evidence'] += [
 'Per-feature intersection audit completed for all 66,653 King-associated road records; output preserves source attributes and original-coordinate geometry as WKT.',
 '98.79% (65,844/66,653) meet the explicitly documented King-alignment screen; 809 records are in non-aligned screen statuses.',
 'CSV readback verified: all six source attributes matched the source rows when identifiers were read as text; all 66,653 WKT geometries round-tripped exactly; LINEARID and source row locator unique; status counts reconcile.'
]
state['operations_completed'] += [
 'Reprojected analysis copies to EPSG:32610 and computed each line/polygon intersection, King share, strongest other-county overlap, and county-union coverage.',
 'Wrote road_boundary_audit.csv and audit_note.md; validated row count, source-field retention, geometry WKT, and status-count reconciliation.'
]
state['validation_gates'] += ['Validated output file paths and final row/status summaries.']
state['artifacts']={'audit_csv':'road_boundary_audit.csv','audit_note':'audit_note.md'}
state['completion_status']='completed_with_source-vintage and spatial-interpretation limitations recorded'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('created',[(p.name,p.stat().st_size) for p in [ws/'road_boundary_audit.csv',ws/'audit_note.md',ws/'skill_task_state.json']])