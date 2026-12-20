import os,pathlib,json
W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Washington county roads and population inventory (2024)

## Decision and method
One record per Washington county (39), keyed by five-digit Census GEOID. The supplied 2024 population table is joined to `counties.geojson` by GEOID. All 374,761 WA line records in `roads_wa.gpkg` (`state_code=WA`) are retained; the source `county_geoid` is not used for allocation. Each line is intersected with county polygons, and only its in-county portion contributes to that county. Length is measured geodesically on the WGS84 ellipsoid (km). The rate is road km per 1,000 residents; it is descriptive, not an accessibility or connectivity measure.

## Results and checks
The inventory totals 276,307.083 km and 7,958,180 residents. County totals range from 1,128.557 km (Wahkiakum) to 24,195.662 km (King). Rates range from 10.339 km/1,000 (King) to 1,306.948 (Ferry). All 39 GEOIDs matched uniquely; county geometries are valid. County clipping reconciles with the line length inside the county-polygon union within 0.00002 m; no county overlap greater than 1 m² was detected. About 393.6 km (0.142%) of source line length is outside the supplied county union and is excluded. The GPKG contains the county polygons and inventory attributes in EPSG:4326; CSV contains the same attributes without geometry.

## Limitations
Inputs are supplied local files, not independently verified. The road layer has no documented as-of date, and the population table does not document its estimation method or exact reference date; “2024” is the supplied field label, not proof of temporal alignment. `RTTYP` is missing on 153,851 records (41.1%); 354 records repeat `LINEARID` and were retained because feature-level duplicates were not established. Thus totals represent supplied centerline geometry—not unique roads, lane-km, road condition, capacity, access, or network connectivity. Small-scale geometry/positional error, boundary vintage differences, and omitted linework are not quantified.

## Reproduce
Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set; requires GeoPandas, pandas, Fiona, Shapely and PyProj. The script validates keys, geometry and length reconciliation before writing outputs.
'''
(W/'decision_note.md').write_text(note)
state={
 'objective':'Create reproducible 2024 Washington county inventory combining supplied road linework and population; allocate cross-boundary roads by within-county length and deliver CSV/GPKG, decision note, analysis script.',
 'definitions':{'population':'county_population.csv population_2024, joined to county polygon by five-digit GEOID','road_length':'WGS84 ellipsoidal geodesic length (km) of supplied WA road line segments clipped to county polygons','rate':'road_length_km / population_2024 * 1000','geography':'39 Washington county polygons (STATEFP=53) from counties.geojson'},
 'method':'Filter roads by state_code=WA; clip each line geometry against each WA county geometry; aggregate geodesic line length by county; join population and emit county polygon layer and attribute CSV.',
 'inputs':[{'path':'counties.geojson','provenance':'AGENT_DATA_DIR local input','crs':'EPSG:4326','observed':'442 national counties, 39 WA records'}, {'path':'roads_wa.gpkg','provenance':'AGENT_DATA_DIR local input, layer roads','crs':'EPSG:4326','observed':'374,761 WA LineStrings; RTTYP null 153,851; 354 repeated LINEARID records; date metadata unavailable'}, {'path':'county_population.csv','provenance':'AGENT_DATA_DIR local input','observed':'population_2024, 39 matching WA GEOIDs, sum 7,958,180; estimation/reference metadata unavailable'}],
 'artifacts':['analysis.py','county_roads.csv','county_roads.gpkg','decision_note.md'],
 'completed_operations':['Filtered the three inputs to matching Washington county geography/population and WA road features.','Clipped road geometry county-by-county and measured geodesic length; calculated km per 1,000 residents.','Validated 39 unique county GEOIDs, valid polygons, population completeness, and county-total vs county-union line length.','Wrote CSV and GPKG county summary layer.'],
 'validation':{'county_count':39,'unique_geoid':True,'population_complete':True,'max_county_overlap_test':'none > 1 m2','county_clipped_length_km':276307.083212,'union_intersection_length_km':276307.083213,'reconciliation_absolute_m':0.000016,'source_line_length_outside_county_union_km':393.556,'outside_fraction_percent':0.14223,'gpkg_crs':'EPSG:4326','gpkg_geometry_valid':True},
 'unresolved_assumptions':['Road layer temporal currency is undocumented; 2024 alignment is not verified.','Population estimate basis/reference date is not documented in supplied data.','Source road classifications contain missing RTTYP values and repeated LINEARID values; no deduplication or classification filtering was applied.','Outside-county linework is excluded; causes not established.'],
 'next_action':'Deliver artifacts and summarize interpretation/limitations; no external verification possible from local inputs.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()),'files',[(p.name,p.stat().st_size) for p in W.iterdir() if p.is_file() and p.name in ['analysis.py','county_roads.csv','county_roads.gpkg','decision_note.md','skill_task_state.json']])