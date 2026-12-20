import os,json
ws=os.environ['AGENT_WORKSPACE']
note='''# Centre County developed-land reconciliation

## Result and definition

I operationalized **developed** as land-cover codes 21–24 and **land** as valid raster cells excluding code 11 (open water). The source raster has 30 m cells in EPSG:5070 (900 m² per cell); its tags do not identify product/version or observation year. Thus these are code-based, pixel-area estimates, not an independently verified land-cover vintage. The 41 Centre County tracts and county polygon were evaluated separately using pixel-center inclusion (`all_touched=False`); cells were not fractionally allocated at boundaries. Tract percentages use developed pixels / non-water valid pixels.

The direct county footprint contains **286,782 developed cells = 258.1038 km² (25,810.38 ha; 63,778.84 acres)**, or **8.9666%** of valid non-water area (2,878.5078 km²). Summing the full tract footprints gives **290,101 cells = 261.0909 km²**, or **9.1040%** of tract land area. For a like-county-footprint comparison, tract cells whose centers fall inside the county polygon sum to 284,929 developed cells (256.4361 km²); that is **1,853 cells / 1.6677 km² below** the direct county result.

## Reconciliation decision

Do not force agreement or prorate totals. The supplied tract union and county polygon are not spatially coincident: their projected vector symmetric difference is **137.207 km²** (74.139 km² county-only; 63.068 km² tract-only). At raster-cell centers, **82,328** county cells have no tract assignment, while **70,079** tract cells fall outside the county polygon; no tract-center overlaps were detected. The county-only cells include 1,853 developed cells, explaining the within-county tract shortfall; the full-tract sum also includes outside-county cells. Boundary/source-vintage provenance is unavailable, so the discrepancy is unresolved, not a land-cover accounting failure.

`tract_reconciliation.csv` has one row per tract and aggregate/reconciliation rows. `analysis.py` reproduces the calculation; `reconciliation_diagnostics.json` records support and class-count diagnostics. Check boundary vintage/provenance before treating the two aggregate estimates as interchangeable.
'''
open(os.path.join(ws,'decision_note.md'),'w').write(note)
state={
 'objective':'Compute developed-land statistics for 41 Centre County, PA tracts and the direct county footprint; reconcile aggregates without hiding support mismatch.',
 'definitions':{'developed':'categorical values 21–24','land_denominator':'valid raster pixels excluding code 11 open water','area':'pixel count × 900 m²; EPSG:5070 raster grid; center-cell assignment all_touched=False','tract_support':'each supplied tract polygon independently; comparison row also restricts tract-cell centers to county polygon'},
 'selected_method':'Rasterize projected county and tract geometries onto the native raster grid; use explicit raster validity mask and nodata; count classes; calculate pixel-area statistics and explicit support diagnostics.',
 'inputs':[{'path':'landcover_pa.tif','crs':'EPSG:5070','pixel_size_m':[30,30],'nodata':0,'band_count':1,'metadata':'categorical raster; year/product not identified in tags'}, {'path':'tracts_pa.gpkg','layer':'tracts','source_crs':'EPSG:4326','selection':'STATEFP=42, COUNTYFP=027; 41 tracts'}, {'path':'counties.geojson','source_crs':'EPSG:4326','selection':'GEOID=42027; one county geometry'}],
 'verified_evidence_artifacts':['tract_reconciliation.csv','decision_note.md','analysis.py','reconciliation_diagnostics.json'],
 'completed_operations':['Inspected raster grid/nodata/histogram and vector schemas/CRS/counts.','Reprojected geometries to raster CRS and rasterized center-in-polygon.','Calculated per-tract and direct county pixel counts, areas, land denominator and percentages.','Measured geometry and raster-center footprint discrepancy.','Reopened CSV/diagnostics and asserted sums, direct developed histogram, pixel-area calculation and reconciliation arithmetic.'],
 'key_results':{'direct_county_developed_pixels':286782,'direct_county_developed_km2':258.1038,'direct_county_developed_pct_of_land':8.966583310978,'full_tract_sum_developed_pixels':290101,'tract_sum_within_county_developed_pixels':284929,'tract_sum_within_county_minus_direct_pixels':-1853,'county_only_center_cells':82328,'tract_only_center_cells':70079,'symmetric_difference_geometry_km2':137.2073795084377,'tract_center_overlap_cells':0},
 'assumptions_and_unresolved':['Codes 21–24 are treated as developed and 11 as open water; source lacks product/year metadata.','Boundary datasets have no verified common vintage/provenance; county-versus-tract footprint discrepancy prevents exact reconciliation.','Center assignment is an approximation at boundaries, not fractional area weighting.'],
 'validation_gates':{'metadata_and_grid':'Passed inspection: single band, EPSG:5070, 30 m, nodata 0; area determinant 900 m².','support':'Passed diagnostics; 0 tract center overlap, but substantial county-only and tract-only raster support remains unresolved.','value_arithmetic':'Passed assertions for aggregates, direct class histogram, area conversion and difference counts.','small_case':'No separate synthetic fixture; analytical output checks performed.','reconciliation':'Not fully reconciled because polygon supports materially differ; values retained separately.'},
 'next_action':'Use decision_note.md and CSV with caveat; obtain source/vintage clarification or a harmonized boundary set before declaring the aggregates equivalent.'}
open(os.path.join(ws,'skill_task_state.json'),'w').write(json.dumps(state,indent=2))
print('created note words',len(note.split()),'and task record')