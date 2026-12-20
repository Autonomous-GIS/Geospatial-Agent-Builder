import os, runpy, json, csv
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); runpy.run_path(str(ws/'analysis.py'),run_name='__main__')
with open(ws/'results.csv',newline='') as f: rows=list(csv.DictReader(f))
print('rows',len(rows),'grid',next(x for x in rows if x['check']=='direct_pixelwise_grid')['result'])
print('maskflags present', 'mask_flags=' in next(x for x in rows if x['check']=='elevation_metadata')['evidence'])
print('note words',len((ws/'decision_note.md').read_text().split()))
state={
 'objective':'Assess whether the supplied Centre County elevation and land-cover rasters can be analyzed together directly; recommend a defensible joint setup and deliver results.csv, decision_note.md (<=400 words), analysis.py.',
 'definitions':{'direct_combination':'Pixelwise/joint-cell analysis by matching array indices, requiring equivalent CRS, dimensions and complete affine transform plus co-located valid cells and comparable data meanings.','area':'Centre County, Pennsylvania, GEOID 42027 from counties.geojson (declared CRS84).','county_rasterization':'Pixel-center inclusion (all_touched=False) on the cropped land-cover grid.'},
 'selected_method':'Inspect Rasterio metadata and masks; compare CRS, shape, complete affine; rasterize Centre County on land-cover-native grid; bilinearly reproject elevation to the exact cropped land-cover grid with nodata explicit; test valid overlap and class/elevation value screens.',
 'inputs':[{'path':'elevation_pa.tif','date':'not provided','provenance':'local supplied input; tags inspected','units':'not declared','observations':'EPSG:4269, 20990x10067, 1 band Float32, 1 arc-second affine, nodata -9999.'},{'path':'landcover_pa.tif','date':'not provided','provenance':'local supplied input; tags inspected','units':'not applicable / not declared','observations':'EPSG:5070, 20480x14336, 1 band UInt8, 30 m affine, nodata 0.'},{'path':'counties.geojson','date':'not provided','provenance':'local supplied input; CRS declared CRS84','observations':'Centre County feature GEOID 42027 selected.'}],
 'verified_evidence_and_artifacts':{'metadata_grid_masks':'results.csv','assessment':'decision_note.md','reproducible_code':'analysis.py'},
 'completed_operations':['Inspected raster CRS, transform, dimensions, bounds, dtype, nodata, scale/offset, units, band descriptions, mask flags, color interpretation and tags.','Verified direct grid mismatch in CRS, dimensions and transform.','Computed county-center land-cover class counts and valid counts.','Performed a test elevation warp to county-cropped land-cover grid; validated finite and joint-valid pixel counts and warped value range.'],
 'results_summary':{'direct_pixelwise':'FAIL','landcover_valid_center_cells':3211251,'bilinear_warp_elevation_valid_cells':3211251,'joint_valid_cells':3211251,'target_grid':'land-cover native EPSG:5070, 30 m'},
 'unresolved_assumptions':['Elevation physical units/vertical reference and exact product provenance are unknown.','Land-cover product legend, definition, and date are unknown; observed codes alone do not certify semantics.','Temporal comparability and actual geolocation accuracy are unverified.','Bilinear elevation resampling assumes a continuous intensive elevation field; use nearest if preserving source sample identity is required.'],
 'validation_gates':{'grid_match':'FAIL direct; CRS, dimensions, affine all differ.','common_valid_coverage':'PASS for test warp on 3,211,251 county-center target cells.','semantics_units':'UNRESOLVED; verify metadata/provenance before scientific interpretation.','artifacts':'Created and checked; decision note 296 words.'},
 'next_action':'Before substantive class-elevation interpretation, obtain source provenance, units/vertical reference, dates, and class legend; then execute the documented selected target-grid warp for the approved use.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
for f in ['results.csv','decision_note.md','analysis.py','skill_task_state.json']:
 print(f,(ws/f).stat().st_size)
