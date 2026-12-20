from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Decision note: King County tract-to-road proximity

**Method and scope.** Results contain one row for each of the 495 supplied King County tracts (GEOID prefix `53033`). A tract location is its Census-supplied `INTPTLAT`/`INTPTLON` internal point—not a centroid or a population-weighted location. Distances are straight-line planar distances from that point to the closest point anywhere along a mapped road line, in meters. Inputs were the supplied Washington tract and road GeoPackages; all 374,761 usable Washington road lines were retained, so a road just across a county boundary can be selected. No road-class filtering was applied.

**Implementation and verification.** `analysis.py` projects inputs to WGS 84 / UTM zone 10N (EPSG:32610), uses GeoPandas' spatially indexed nearest join, and resolves equal-distance ties to one row by road ID and source order. A seeded reference sample of 25 origins was compared against exhaustive Shapely distances to every road line: maximum absolute difference was **0.000 m** (tolerance 0.000001 m). All five unit tests passed (coincident, distant, empty, tied and border-origin cases). All 495 internal points were covered by their corresponding tract polygons. Output distances range from 0.033 to 3,936.061 m (median 32.102 m); no tract lacked a matched road.

**Interpretation limits.** This is geometric proximity to the supplied mapped linework, not walking/driving travel distance, route availability, network connectivity, an entrance/access measure, or proof a road is usable. Census internal points are single representative locations; they do not describe where tract residents live, how population is distributed, or within-tract variation. Results depend on completeness and definitions of the supplied road layer. A nearest road across a county boundary is intentionally allowed.

Re-run with: `python analysis.py --tracts tracts_wa.gpkg --roads roads_wa.gpkg --output results.csv`. Run tests with `python -m unittest -v test_analysis.py`.
'''
(ws/'decision_note.md').write_text(note)
state={
 'objective':'Measure geometric proximity of King County, WA census tract representative locations to the supplied mapped roads; deliver reproducible CSV, method note, program, and tests.',
 'definitions':{'origin_population':'495 tracts with GEOID prefix 53033','origin_location':'Census INTPTLAT/INTPTLON internal point; not population-weighted','target':'all nonempty LineString/MultiLineString road features in supplied WA road layer; no class filtering','quantity':'minimum planar point-to-line distance in meters; not network access'},
 'method':'GeoPandas sjoin_nearest with spatial index, EPSG:32610, deterministic tie reduction to one row per tract; seeded exhaustive Shapely reference checks.',
 'inputs':[{'path':'input/tracts_wa.gpkg','layer':'tracts','features':1784,'crs':'EPSG:4326','fields_used':['GEOID','NAME','NAMELSAD','INTPTLAT','INTPTLON']},{'path':'input/roads_wa.gpkg','layer':'roads','features':374761,'crs':'EPSG:4326','fields_used':['LINEARID','FULLNAME'],'geometry':'LineString'}],
 'verified_evidence':{'King_tract_count':495,'all_internal_points_covered_by_own_tract':True,'roads_usable':374761,'validation':{'sample_n':25,'sample_seed':20250308,'reference':'exhaustive Shapely point-to-all-road-line distances','max_absolute_error_m':0.0,'tolerance_m':1e-6,'passed':True},'unit_tests':{'passed':5,'failed':0},'result_distance_m':{'min':0.033,'median':32.102,'max':3936.061},'unmatched':0},
 'artifacts':['analysis.py','test_analysis.py','results.csv','decision_note.md'],
 'completed_operations':['Inspected GeoPackage layers, schema, CRS and feature counts','Filtered GEOID prefix 53033','Constructed Census internal-point origins and projected points and all supplied road lines','Ran indexed nearest join and tie resolution','Checked 25 origins exhaustively against every road line','Ran five geometry/edge-case unit tests','Verified one result per GEOID and internal points covered by source tracts'],
 'assumptions_and_limits':['UTM zone 10N is suitable for King County local metric distance; distant statewide road features are not candidates for a King County nearest point in practice.','Distances are Euclidean geometry proximity; no route/access interpretation.','Data completeness, positional accuracy, date and detailed road inclusion criteria are not documented in the supplied files.','Internal point does not represent residents or within-tract location variation.'],
 'validation_gates':{'exactly_one_row_per_tract':'passed','indexed_vs_exhaustive_reference':'passed','edge_fixture_tests':'passed','CRS_metric':'passed'},
 'next_action':'Deliver artifacts; no unresolved computational gate.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()))
for f in ['results.csv','decision_note.md','analysis.py','test_analysis.py','skill_task_state.json']:
 p=ws/f; print(f,p.stat().st_size)
