import os, pathlib, json, geopandas as gpd, pandas as pd, pyproj, shapely
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
state={
 'objective':'Estimate mapped road centerline amount near each recorded OPEN hospital in Travis County, Texas, at two neighborhood scales; deliver hospital-level CSV and methods explanation.',
 'definitions':{'population':'Hospital records with state TX, county Travis, county_fips 48453, status OPEN.','metric':'Total length of supplied road-layer line features clipped to circular buffers, plus road km per buffer km².','scales':'1 km and 5 km Euclidean-radius buffers around recorded hospital coordinates.','road_eligibility':'All line features in roads_tx.gpkg layer roads; no class filter or deduplication, as no user eligibility rule supplied.','boundary':'Complete circles, not clipped to county; include roads across county borders; overlapping hospital circles independently count roads.'},
 'selected_method':'Planar vector clipping/intersection of road centerlines with 1 km and 5 km circular buffers, sum clipped lengths and divide by full circular buffer area. EPSG:32614 used for local distance, buffer, length and area measurement.',
 'inputs':[
  {'path':str(r/'hospitals.csv'),'provenance':'provided input','date':'not supplied','units':'coordinates in decimal degrees; fields include source/status/type'},
  {'path':str(r/'roads_tx.gpkg'),'provenance':'provided input, roads layer','date':'not supplied','crs':'EPSG:4326','features':1489348,'geometry':'LineString'},
  {'path':str(r/'counties.geojson'),'provenance':'provided input; used for county membership check','date':'not supplied','crs':'EPSG:4326'}],
 'verified_evidence':{'road_layer_metadata':{'crs':'EPSG:4326','count':1489348,'fields':['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']},'hospital_filter_count':27},
 'completed_operations':['Inspected input schemas, CRS, counts, local road classes and geometric validity.','Selected documented 1 km and 5 km scales because user did not specify radii; preserved all road-layer linework.'],
 'unresolved_assumptions':['Input source dates and network completeness/positional accuracy are not supplied.','All road-layer classes are treated as infrastructure; unknown whether coincident distinct records are independent roads or duplicate mappings.'],
 'validation_gates':['Check CRS and coordinate plausibility; validity and IDs.','Verify clipping and units with hand-checkable synthetic case.','Check zeros, intersections/boundary logic, candidate coverage and output reconciliation.'],
 'next_action':'Compute hospital-specific clipped road km and density; save CSV, methods, and QA.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(w)
