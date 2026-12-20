from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County road-selection comparison

## Results

Compared `county_geoid == 42027` with a mapped `intersects` test against Centre County (GEOID 42027) in `counties.geojson`. Of 595,975 source road features, the recorded-code rule selects **8,123** and mapped intersection selects **8,152**. **7,930** match both; **193** are code-only (recorded as Centre but do not intersect its mapped polygon); **222** are mapped-only (intersect Centre but carry another county code). Thus there are **415 disagreements**, and the union contains **8,345** distinct source features/LINEARIDs. Mapped-only features have other recorded codes, consistent with roads crossing county coding boundaries.

The spatial predicate includes any 2-D contact. One of the 8,152 mapped-intersecting features only touches the boundary and yields zero clipped length; **8,151** contribute positive in-county length. In `results.csv`, each row is a source feature in the union; `comparison` labels the two disagreements and the overlap. `source_row` is its zero-based position in the input read order; `LINEARID` is also supplied.

## Recommendation

For county length reporting, select roads by mapped intersection with the county polygon, then **clip each selected line to the polygon** and sum the clipped lengths—not the full source-feature lengths. This allocates only the in-county segments of cross-boundary roads and excludes the 193 code-only geometries outside the mapped county. The all-feature 2-D clipped total is **6,696.670 km** (EPSG:26918, meters converted to km); the boundary-only touch contributes zero. The selection includes every source road class, with no access/ownership filter, so treat this as a geometric network total, not necessarily an official public-road or county-maintained-road mileage.

## Method and limits

Inputs are EPSG:4326; both layers were valid and had no missing road geometries. The mapped predicate was evaluated against the county polygon in the source CRS; clipped lengths were measured in local projected EPSG:26918. No geometry repair or class filter was applied. This is a planar 2-D line/polygon result and does not resolve grade separation, access legality, or road ownership. `analysis.py` reproduces the comparison and writes `results.csv`.
'''
(ws/'decision_note.md').write_text(note)
state={
'objective':'Compare Centre County, PA road selection by recorded county code versus mapped county intersection; quantify disagreements and recommend extraction for county length reporting.',
'definitions':{'target':'Centre County, GEOID 42027','recorded_rule':'roads.county_geoid equals string 42027','mapped_rule':'source road geometry intersects the mapped county polygon; any 2-D boundary or interior contact counts','reporting_recommendation':'Select mapped-intersecting road records, clip to county polygon, and sum in-county line lengths; do not sum whole feature lengths.'},
'method':'GeoPandas indexed predicate in source CRS; direct predicates on all 8,152 indexed candidates independently matched. Reproject road geometries and county polygon to EPSG:26918 for clipped lengths. No clipping to create comparison output geometry; CSV retains feature metrics only.',
'inputs':[{'path':'roads_pa.gpkg','layer':'roads','rows':595975,'crs':'EPSG:4326','geometry':'LineString','fields':['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'],'null_empty_invalid_geometry':0,'LINEARID_nulls':0},{'path':'counties.geojson','rows':442,'crs':'EPSG:4326','target_county':'42027 Centre','geometry':'valid Polygon'}],
'evidence_and_artifacts':{'results_csv':'results.csv','decision_note':'decision_note.md','analysis_script':'analysis.py','validation':'source-CRS indexed intersects IDs agreed with direct per-candidate predicates (8152); saved CSV re-opened; 8345 rows, unique source_row and LINEARID, all source geometries valid.'},
'completed':{'recorded_count_selection':8123,'mapped_intersection_selection':8152,'both':7930,'recorded_only':193,'mapped_only':222,'total_disagreements':415,'union_features':8345,'mapped_intersections_with_positive_clipped_length':8151,'clipped_length_km_epsg26918':6696.669831},
'assumptions_and_limits':['All road feature classes retained; public access, ownership, route direction, and road-category policy were not specified and not inferred.','Mapped intersection is 2-D; one boundary-only touch has zero in-county length.','Length is planar in UTM zone 18N; output is geometric centerline length, not official jurisdiction mileage.'],
'validation_gates':['CRS equality established for spatial predicate; suitable projected linear CRS used for length.','No invalid, empty, or missing road geometries.','Boundary-only feature identified and has zero clipped length.','One row per source record and unique LINEARIDs in comparison union.','Indexed output checked independently by direct predicates.','CSV saved and reopened for row counts, disagreement categories, uniqueness, and length checks.'],
'next_action':'Deliver results.csv, decision_note.md, and analysis.py.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note word count',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 p=ws/f; print(f,p.stat().st_size)
