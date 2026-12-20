import os, geopandas as gpd, rasterio, numpy as np
from rasterio.mask import mask
from shapely.geometry import box
p=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(p,'counties.geojson')); c=g[g.GEOID.astype(str)=='42027'].copy()
print('county n',len(c),'crs',c.crs,'valid',c.geometry.is_valid.tolist(),'empty',c.geometry.is_empty.tolist(),'bounds',c.total_bounds)
with rasterio.open(os.path.join(p,'landcover_pa.tif')) as s:
 c=c.to_crs(s.crs); print('projected bounds',c.total_bounds,'raster bounds',s.bounds,'area km2',c.geometry.area.sum()/1e6)
 a,t=mask(s,[x.__geo_interface__ for x in c.geometry],crop=True,all_touched=False,filled=False)
 m=np.ma.getmaskarray(a[0]); v=a[0].compressed()
 print('shape',a.shape,'transform',t,'masked',m.sum(),'valid',len(v),'values',dict(zip(*np.unique(v,return_counts=True))))
 print('coverage ratio',len(v)/m.size,'outbounds',s.bounds)