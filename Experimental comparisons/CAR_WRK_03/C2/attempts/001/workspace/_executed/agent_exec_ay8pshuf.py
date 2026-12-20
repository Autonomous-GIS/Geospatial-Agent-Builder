import os, json, csv
w=os.environ['AGENT_WORKSPACE']
note='''# Decision note — simplified Centre County land cover

**Decision and support.** I clipped the supplied Pennsylvania categorical raster to Centre County (county GEOID 42027), selected by state/county identifier and name from `counties.geojson`. The source grid is 30 m in EPSG:5070; pixel-center masking (`all_touched=False`) assigns cells to the county. Mapped area is calculated as cell count × 900 m², appropriate for this projected equal-area grid.

**Class crosswalk.** Using the standard NLCD-style meanings of the observed codes, 21–24 are Developed; 41–43 Forest; 11 Water (open water); all remaining observed codes are Other: 31, 52, 71, 81, 82, 90, 95. Thus agricultural, barren, shrub/grass, and wetland categories are combined into Other; wetlands are not counted as open water. NoData is excluded, not treated as a class.

**Summary.** The clipped output contains 3,211,251 valid 30 m cells (2,890.1259 km²): Forest 72.39% (2,092.0671 km²), Other 18.28% (528.3369 km²), Developed 8.93% (258.1038 km²), and Water 0.40% (11.6181 km²). Counts reconcile to all valid cells.

**Limits.** The raster has no embedded legend, source date, or product provenance; code meanings are therefore an explicit standard-code interpretation, not independently confirmed metadata. The boundary file and raster were not accompanied by independent reference observations. This is a simplified descriptive map, not an accuracy assessment or a claim about current conditions. County-edge cells follow the pixel-center rule, so area and boundary detail are grid-dependent.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
# verify delivery and CSV reconciliation
paths=['map.png','map_data.csv','decision_note.md','analysis.py']
for name in paths: print(name,os.path.getsize(os.path.join(w,name)))
with open(os.path.join(w,'map_data.csv'),newline='') as f: rows=list(csv.DictReader(f))
print('csv rows',rows)
assert len(note.split())<=400
assert sum(int(r['pixel_count']) for r in rows[:-1]) == int(rows[-1]['pixel_count'])
state={
 'objective':'Create simplified categorical land-cover map and summary for Centre County, Pennsylvania.',
 'definitions':{'county':'GEOID 42027, Centre','categories':{'Developed':[21,22,23,24],'Forest':[41,42,43],'Water':[11],'Other':[31,52,71,81,82,90,95]},'other_note':'Includes remaining mapped categories, including wetlands; NoData excluded.'},
 'method':'Clip source categorical raster to county using pixel-center inclusion; explicit code lookup crosswalk; count cells and compute area from projected grid cell area; render categorical map.',
 'inputs':[{'path':'input/landcover_pa.tif','observed':'single band uint8, EPSG:5070, 30m, NoData 0; observed codes 11,21,22,23,24,31,41,42,43,52,71,81,82,90,95','provenance':'Embedded tags do not identify product or date.'},{'path':'input/counties.geojson','observed':'EPSG:4326; filtered by GEOID 42027 and name Centre.'}],
 'evidence_artifacts':['map.png','map_data.csv','decision_note.md','analysis.py'],
 'operations_completed':['Inspected raster and county inputs','Clipped and crosswalked valid cells','Calculated class area and proportions','Rendered PNG; visually checked extent, legend, and fill','Wrote note and analysis script'],
 'validation':{'valid_cells':3211251,'pixel_area_km2':0.0009,'mapped_area_km2':2890.1259,'class_counts_sum_to_valid_cells':True,'output_class_codes':[1,2,3,4],'independent_thematic_validation':'Unavailable; accuracy not assessed'},
 'unresolved_assumptions':['Input raster code interpretation uses standard NLCD-style definitions, not embedded metadata','Source date/provenance unknown'],
 'next_action':'Deliver artifacts; user should confirm source raster legend/date if authoritative thematic interpretation is required.'}
with open(os.path.join(w,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
