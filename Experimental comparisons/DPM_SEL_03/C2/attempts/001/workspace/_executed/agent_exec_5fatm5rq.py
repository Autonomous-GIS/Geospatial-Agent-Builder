from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County road-selection comparison

## Results

Compared `county_geoid == 42027` with intersection against Centre County (GEOID 42027) in `counties.geojson`. Of 595,975 source road features, the recorded-code rule selects **8,123** and mapped intersection selects **8,152**. **7,930** match both; **193** are code-only (recorded as Centre but do not intersect its mapped polygon); **222** are mapped-only (intersect Centre but carry another county code). Thus there are **415 disagreements** and the union contains **8,345** distinct source features/LINEARIDs. Mapped-only features are recorded under other county codes.

The spatial predicate counts any 2-D contact. `results.csv` contains one row per source feature in the union; `comparison` labels the overlap and disagreements, with both inclusion flags and lengths. `source_row` is the zero-based position in the input read order; `LINEARID` is also supplied.

## Recommendation

For county length reporting, select roads by mapped intersection with the county polygon, clip each selected line to the polygon, and sum the clipped—not full-feature—lengths. Clipping removes out-of-county portions of cross-boundary features; code-only records outside the mapped polygon contribute no length. The all-feature clipped total is **6,696.453 km** (EPSG:26918, meters converted to km). All 8,152 intersecting features have positive clipped length under this method. The result retains all source road classes and has no access/ownership filter; treat it as a geometric network total, not necessarily official public-road or county-maintained mileage.

## Method and limits

Both inputs are EPSG:4326; the target county polygon is valid and road geometries have no missing, empty, or invalid records. The mapped predicate was evaluated in the source CRS, then road portions were clipped in that same CRS; only the clipped geometries were reprojected to local metric EPSG:26918 for length measurement. Indexed matches agreed with a direct predicate check over all roads. No geometry repair or class filter was applied. This planar 2-D result does not resolve grade separation, access legality, or ownership. `analysis.py` reproduces the comparison and writes `results.csv`.
'''
(ws/'decision_note.md').write_text(note)
state=json.loads((ws/'skill_task_state.json').read_text())
state['method']='GeoPandas indexed intersects in source CRS; compared with direct per-feature predicate over the full road layer (exact same 8152 row IDs). Clip mapped-intersecting road geometries to the county polygon in the shared source CRS; reproject only clipped portions to EPSG:26918 for metric lengths. CSV stores feature comparison and length metrics.'
state['completed'].update({'mapped_intersections_with_positive_clipped_length':8152,'clipped_length_km_epsg26918':6696.452599})
state['assumptions_and_limits']=['All road feature classes retained; public access, ownership, route direction, and road-category policy were not specified and not inferred.','Mapped intersection and clipping use planar 2-D geometry in EPSG:4326; all mapped-intersecting records yielded positive line length after clipping.','Length of clipped portions is measured in local UTM zone 18N (EPSG:26918); output is geometric centerline length, not official jurisdiction mileage.']
state['validation_gates']=['CRS equality established for spatial predicate; clipped lengths reprojected to local metric CRS.','Roads and target county geometry non-null/non-empty/valid.','Indexed query IDs match direct predicates for every road record.','One row per source record and unique LINEARIDs in comparison union.','Saved CSV reopened and validated for row count, uniqueness, selection flags, and disagreement categories.']
state['next_action']='Deliver results.csv, decision_note.md, and analysis.py.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('word count',len(note.split()))