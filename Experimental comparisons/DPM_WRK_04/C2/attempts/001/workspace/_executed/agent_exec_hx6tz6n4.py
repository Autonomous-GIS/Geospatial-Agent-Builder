from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County land-cover extract — decision note

**Decision.** Deliver a one-band, county-masked extract from the supplied `landcover_pa.tif`, using the supplied county boundary feature with GEOID `42027` (Centre County, Pennsylvania). The raster is categorical `uint8`, EPSG:5070, 30 m pixels, with source nodata `0`. Its metadata supplies no acquisition/product date or band description.

**Method and spatial meaning.** The target polygon is identified by GEOID and verified non-empty/valid in the input GeoJSON (EPSG:4326), then reprojected to the raster CRS; coordinates were not merely relabeled. The output retains the source grid and cell values without resampling. It is cropped to the county polygon’s grid-aligned bounding window and masks cells whose pixel centers fall outside the county (`all_touched=False`), as well as source nodata. Thus this is a cell-level land-cover extract—not a county summary, interpolated surface, or subpixel boundary representation. `0` remains nodata, not a land-cover class.

**Result.** `county_landcover.tif` is 3,164 × 2,149 cells, EPSG:5070, DEFLATE-compressed, 438,712 bytes. There are 3,211,251 valid county pixel centers; no selected county cells were source nodata. The crop includes 3,588,185 cells outside the county, written as nodata. Class codes and counts are listed in `metadata.csv`; no class legend was supplied, so codes are not assigned meanings here.

**Validation and limits.** The script reopens the output and checks CRS, dimensions, transform, band/dtype and nodata; independently recreates the center-inclusion mask on the output grid; compares every retained output value to its source-grid window; and verifies the output nodata mask. All checks passed. Geographic accuracy is limited by the supplied county boundary and raster’s unknown provenance/date and nominal 30 m support; the raster describes cells, not precise conditions at every location along the county line. `analysis.py` reproduces the outputs from the read-only inputs.
'''
(ws/'decision_note.md').write_text(note)
state={
 'objective':'Create a compact, geographically accurate Centre County, PA land-cover extract and supporting metadata/validation artifacts.',
 'definitions':{'county':'GEOID 42027, Centre County, Pennsylvania','raster_quantity':'single-band categorical land-cover class codes; uint8','spatial_support':'30 m cells on source EPSG:5070 grid','selection':'cell centers within county polygon; output crop is polygon bounding window; outside polygon and source nodata encode as nodata 0'},
 'method':'Reproject known county geometry EPSG:4326 to source EPSG:5070; rasterio.mask crop on source grid, all_touched=False; retain original values, no resampling; DEFLATE tiled GeoTIFF.',
 'inputs':[{'path':'landcover_pa.tif','provenance':'supplied read-only input','crs':'EPSG:5070','dimensions':'20480x14336','pixel_size':'30x30 map units','dtype':'uint8','bands':1,'nodata':0,'date':'not in raster metadata'},{'path':'counties.geojson','provenance':'supplied read-only input','crs':'EPSG:4326','selected_feature':'GEOID 42027; valid non-empty polygon'}],
 'verified_evidence_artifacts':['county_landcover.tif','metadata.csv','decision_note.md','analysis.py'],
 'completed_operations':['Located target county by GEOID','Inspected CRS/grid/nodata/source tags and vector geometry validity','Created cropped, masked output','Compared all retained pixel values with source window','Verified output grid metadata and nodata mask after reopen','Recorded class counts and input SHA-256 checksums'],
 'validation':{'output_dimensions':'3164x2149','county_selected_cells':3211251,'source_nodata_inside_county':0,'crop_cells_outside_county':3588185,'output_bytes':438712,'status':'passed'},
 'unresolved_assumptions':['Input vector boundary is the intended county boundary; no independent boundary reference supplied.','Source raster acquisition date, thematic legend, and product lineage are not present in metadata.','Center-inclusion rule chosen for cell-based county extract; boundary accuracy remains limited by input boundary and 30 m raster support.'],
 'next_action':'None; deliver outputs.'}
(ws/'decision_note.md').write_text(note)
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()),'state saved')