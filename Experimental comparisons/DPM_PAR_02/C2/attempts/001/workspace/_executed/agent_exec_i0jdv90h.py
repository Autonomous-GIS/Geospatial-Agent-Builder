import os, pathlib, json
import rasterio
from rasterio.enums import Resampling
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
for fn in ['elevation_fl.tif','landcover_fl.tif']:
 p=root/fn
 with rasterio.open(p) as ds:
  print(fn, {'crs':str(ds.crs),'width':ds.width,'height':ds.height,'count':ds.count,'dtype':ds.dtypes,'nodata':ds.nodata,'transform':tuple(ds.transform),'bounds':tuple(ds.bounds),'res':ds.res,'driver':ds.driver,'units':ds.units,'descriptions':ds.descriptions,'colorinterp':[str(x) for x in ds.colorinterp],'maskflags':[[str(f) for f in fs] for fs in ds.mask_flag_enums]})
  print('tags',ds.tags())
  print('band tags', ds.tags(1))
with open(root/'counties.geojson') as f: gj=json.load(f)
print('geojson crs',gj.get('crs'),'features',len(gj['features']))
print('props keys',gj['features'][0]['properties'])
print('bbox',gj.get('bbox'))
state={'objective':'Prepare Miami-Dade County elevation and land-cover rasters on a common analysis grid; deliver named GeoTIFFs and grid_metadata.json.', 'definitions':{'area':'Miami-Dade County, Florida, using supplied counties.geojson geometry','compatible':'identical CRS, affine transform, dimensions, bounds; variables retain meaningful resampling and nodata.'},'method':'Inspect supplied raster metadata and county polygons; define a common grid based on source resolution and compatible projected CRS, clip to county support, warp with semantics-specific resampling.', 'inputs':[], 'verified_evidence':[], 'completed_operations':['Enumerated supplied files'], 'unresolved_assumptions':['County feature attribute and geometry CRS need inspection.','Raster measurement semantics/source periods need metadata inspection; if absent will report uncertainty.'], 'validation_gates':['Check CRS/grid equality, raster readability, valid coverage/nodata, value domains and county footprint.'],'next_action':'Inspect full raster and boundary metadata.'}
for fn in ['elevation_fl.tif','landcover_fl.tif','counties.geojson']:
 state['inputs'].append({'path':str(root/fn),'size_bytes':(root/fn).stat().st_size})
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
