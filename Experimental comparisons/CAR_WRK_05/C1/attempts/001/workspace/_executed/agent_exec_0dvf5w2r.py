import os,json
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); W.mkdir(parents=True,exist_ok=True)
state={
 'objective':'Map recorded 2024 PM2.5 monitoring locations in King County, Washington, and regional developed-land context without implying measured concentrations between sites.',
 'definitions':{'geography':'King County, Washington (GEOID 53033); surrounding counties shown for context','time':'2024 local-date records','mapped_metric':'Arithmetic mean of valid PM2.5 values from one 24-HR BLK AVG channel per physical site; displayed in source units (micrograms/cubic meter, LC)','site_count':'Unique site_num locations, not POC channels'},
 'method':'Select King County 2024 records with sample_duration exactly 24-HR BLK AVG. Retain one channel at each unique site_num; summarize valid observations by site and map point values only. Crop categorical land-cover raster to common projected map extent; do not interpolate PM2.5.',
 'inputs':[{'path':'pm25_daily.csv','date':'2023-01-01 through 2024-12-31','units':'source units; sample_duration varies','provenance':'provided task input'}, {'path':'counties.geojson','date':'not stated','units':'EPSG:4326 county polygons with GEOID/NAME','provenance':'provided task input'}, {'path':'landcover_wa.tif','date':'not stated','units':'30 m raster; EPSG:5070; nodata=0','provenance':'provided task input; no class legend metadata observed'}],
 'verified_evidence':{'task_input_files':['pm25_daily.csv','counties.geojson','landcover_wa.tif'],'king_2024_rows':2991,'physical_locations':4,'selected_support':'24-HR BLK AVG; one near-daily POC per location; other hourly and sparse 24 HOUR records excluded','raster_codes_in_king':[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]},
 'artifacts':['monitor_map.png','landcover_context_map.png','mapped_values.csv','decision_note.md','analysis.py'],
 'completed_operations':['Inspected input schemas, CRS, resolution, date coverage, monitoring durations, site/channel combinations, county identifier, and raster category values in King County.'],
 'unresolved_assumptions':['Raster codes are interpreted as standard NLCD-style categorical codes because no class-legend metadata is embedded; source product/year not specified.','Annual arithmetic means summarize available 24-hour block-average records and are not population-weighted or complete-year means.'],
 'validation_gates':['Check unique site IDs and coordinates against source rows.','Check map projection/extent and categorical legend/NoData handling.','Confirm no interpolation and clearly mark unmonitored areas.','Reconcile CSV displayed values to mapped labels/color values.'],
 'next_action':'Implement and validate deliverables.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
