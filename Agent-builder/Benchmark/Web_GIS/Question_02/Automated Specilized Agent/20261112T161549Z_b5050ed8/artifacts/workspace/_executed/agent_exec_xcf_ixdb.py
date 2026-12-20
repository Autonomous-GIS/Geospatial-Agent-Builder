import os, json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Deliver a browser-based local explorer for Brooklyn park-property footprints and school locations, usable in borough-wide and neighborhood views.',
 'definitions':{'geographic_support':'Brooklyn, NYC; 69 2020 Neighborhood Tabulation Areas (NTAs).','temporal_support':'Source snapshot date unknown; GeoPackage table metadata timestamps are 2026-11-12 and are not assumed to be observation dates.','park_quantity':'Count of non-retired source park-property polygon records (not unique park sites and not proof of public access).','school_quantity':'Count of source school point records (600 unique ATS identifiers).'},
 'selected_method':'Static single-page Leaflet explorer: borough-wide NTA choropleth and neighborhood drill-down with detailed park polygons and school points; precomputed aggregation and display clipping in Python.',
 'required_inputs':[{'path':'Data/park_property_footprints_nyc.gpkg','units':'geographic features; EPSG:4326','provenance':'Provided source bundle; filtered borough=B.'},{'path':'Data/nta_brooklyn.gpkg','units':'69 polygons; EPSG:4326','provenance':'Provided source bundle; 2020 NTA identifier fields.'},{'path':'Data/schools_brooklyn.gpkg','units':'600 point records; EPSG:4326','provenance':'Provided source bundle; ATS identifier and school name.'}],
 'verified_evidence':{'park_records_brooklyn':628,'school_records':600,'school_unique_ATS':600,'nta_count':69,'source_crs':'EPSG:4326','all_geometry_valid':True,'park_status':'All 628 Brooklyn rows have retired=False; source field park_data_semantics says property/acquisition and public accessibility is not certified.'},
 'artifact_paths':[],
 'completed_operations':['Inspected GeoPackage layers, schemas, CRSs, feature counts, geometry types and extents.','Checked geometry validity and school ATS uniqueness.','Confirmed Brooklyn parks are selected using borough=B; unfiltered source includes other boroughs.'],
 'unresolved_assumptions':['Source observation/vintage dates and authoritative upstream URLs are not included in the package.','Basemap tiles and Leaflet are loaded from public internet CDNs; app data is embedded locally.'],
 'validation_gates':['Reconcile displayed totals and neighborhood allocation to source records.','Check output GeoJSON coordinates/data, embedded JSON, and HTML asset paths.','Make the distinction between property records and accessible parks explicit; label counts and source date caveat.'],
 'next_action':'Prepare neighborhood assignments in EPSG:2263, build HTML/README, and validate generated feature counts and payload.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(w/'skill_task_state.json')