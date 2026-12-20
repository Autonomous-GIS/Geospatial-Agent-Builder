import os, pathlib, json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
state={
 "objective":"Implement and execute two independent calculations of developed-land area for Miami-Dade County, Florida, using supplied county GeoJSON and Florida land-cover raster; assess agreement.",
 "definitions":{"county":"GeoJSON feature GEOID 12086, NAME Miami-Dade","developed_classes":[21,22,23,24],"area_units":"projected square metres converted to hectares and square kilometres","calc_1":"center-in-polygon developed raster cells multiplied by 30 m x 30 m cell area","calc_2":"fractional developed-cell/polygon intersections: exact clipped area for boundary cells plus full area for interior cells"},
 "inputs":[{"path":"AGENT_DATA_DIR/counties.geojson","observed":"Feature collection; source CRS OGC CRS84; selected GEOID 12086"},{"path":"AGENT_DATA_DIR/landcover_fl.tif","observed":"single-band uint8 GeoTIFF, EPSG:5070, 30 m north-up grid, nodata 0; values include familiar NLCD codes 21-24"}],
 "selected_method":"Compare center-cell inclusion with a distinct fractional pixel-polygon intersection method, using only valid raster cells; transform Miami-Dade geometry from declared CRS84 to raster CRS.",
 "verified_evidence":[],"artifacts":[],"completed_operations":[],
 "assumptions":["Land-cover codes 21–24 are treated as developed classes (standard NLCD developed intensity categories); the input itself has no legend, band description or provenance metadata to independently certify its thematic ontology.","30 m projected cell area is taken from the raster affine transform in EPSG:5070.","No web/external sources are available in this offline run; this estimates area represented by the supplied raster, not current ground truth."],
 "validation_gates":["confirm raster and vector CRS/georeferencing and selected feature","validity mask propagation and developed-class definition explicit","independent method results and agreement computed","tests exercise known exact-area and center-cell cases","written output CSV and code are reproducible"],
 "unresolved_assumptions":["Source vintage, classification accuracy and code legend are not provided; thematic validity is unverified."],"next_action":"Implement calculations, execute against inputs, run tests, inspect generated output."}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print(ws/'skill_task_state.json')