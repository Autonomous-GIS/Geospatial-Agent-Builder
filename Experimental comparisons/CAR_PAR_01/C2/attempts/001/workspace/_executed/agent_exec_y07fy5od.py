import rasterio, pathlib, os, json, numpy as np
from rasterio.warp import transform_bounds
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
p=root/'elevation_az.tif'
with rasterio.open(p) as s:
 print('profile',s.profile)
 print('crs',s.crs,'units',s.crs.linear_units if s.crs and s.crs.is_projected else None,'bounds',s.bounds,'res',s.res,'nodata',s.nodata,'masks',s.mask_flag_enums)
 print('tags',s.tags()); print('bandtags',s.tags(1)); print('sample',s.read(1,window=((0,min(10,s.height)),(0,min(10,s.width)))))
 print('county json')
 gj=json.load(open(root/'counties.geojson')); print('features',len(gj['features']), 'crs',gj.get('crs')); print([(f['properties'],f['geometry']['type']) for f in gj['features'][:2]])
