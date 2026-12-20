import os, json, rasterio, geopandas as gpd, numpy as np
from rasterio.warp import transform_bounds
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
print('versions rasterio',rasterio.__version__)
p=os.path.join(d,'elevation_pa.tif')
with rasterio.open(p) as s:
 print('meta',s.profile)
 print('bounds',s.bounds,'res',s.res,'crs',s.crs,'nodata',s.nodata,'units',s.units,'scales',s.scales,'offsets',s.offsets,'tags',s.tags())
 print('mask flags',s.mask_flag_enums)
 a=s.read(1,window=((0,min(100,s.height)),(0,min(100,s.width))),masked=True)
 print('sample',a.shape,a.count(),a.min(),a.max(),a.dtype)
g=os.path.join(d,'counties.geojson'); counties=gpd.read_file(g)
print('county crs',counties.crs,'columns',counties.columns.tolist(),'n',len(counties)); print(counties[['NAME','STATE_NAME']].head() if 'NAME' in counties.columns else counties.head())
print('Centre rows',counties[counties.astype(str).apply(lambda x:x.str.contains('Centre',case=False).any(),axis=1)].to_string(index=False)[:1000])
