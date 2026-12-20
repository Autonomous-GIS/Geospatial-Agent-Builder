import os,json,pathlib
w=pathlib.Path(os.environ['AGENT_WORKSPACE'])
state={
 'objective':'Estimate share of King County, Washington developed land on relatively steep terrain at two thresholds, reporting usable data coverage.',
 'definitions':{'developed':'NLCD-style land-cover classes 21-24, inferred from observed codes; nominal categorical values.','steepness':'slope in degrees, derived from elevation with Horn 3x3 gradient; thresholds 15° and 30° (inclusive).','estimand':'steep developed area / jointly valid developed area in county; not extrapolated to areas without valid slope.'},
 'selected_method':'Use land-cover native EPSG:5070 30 m grid, reproject elevation by bilinear interpolation, compute Horn slope with 3x3 fully valid neighborhood, rasterize county center-in-pixel; compare threshold sensitivity.',
 'inputs':[{'path':'counties.geojson','date':'not supplied','units':'geometry','provenance':'user-supplied local input; CRS84'}, {'path':'landcover_wa.tif','date':'not supplied','units':'30 m categorical grid','provenance':'user-supplied local input; EPSG:5070'}, {'path':'elevation_wa.tif','date':'not supplied','units':'unknown metadata; values assumed meters','provenance':'user-supplied local input; EPSG:4269, approx 0.00027778 degree grid'}],
 'verified_evidence':['WA King County feature identified by GEOID 53033; CRS84 GeoJSON.','Land-cover codes in King County include 21,22,23,24 and 0 nodata; class definitions treated as NLCD convention.','DEM and land-cover grids differ in CRS and resolution; DEM values lack declared vertical units.'],
 'artifacts':[], 'completed_operations':[],
 'assumptions':['DEM elevation values are meters based on plausible sampled elevations; source metadata does not state vertical units/datum.','Landcover codes 21-24 mean developed (NLCD convention); metadata is absent.','Boundary pixels included by center-in-polygon; each selected grid cell contributes 900 m².'],
 'validation_gates':['report valid landcover, valid slope and joint coverage in county; report developed-land slope coverage','test two thresholds; retain same grid, footprint and denominator','never classify missing elevation as flat'],
 'next_action':'Implement analysis and validate counts, masks, coverage and outputs.'}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(w)"});