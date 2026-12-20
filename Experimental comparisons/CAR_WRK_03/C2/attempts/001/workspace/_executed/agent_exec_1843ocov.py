import os, geopandas as gpd, rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
root=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(root,'counties.geojson'))
f=g[(g['GEOID'].astype(str)=='42027') | ((g['STATEFP'].astype(str)=='42')&(g.NAME=='Centre'))]
print(f[['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_string(index=False))
with rasterio.open(os.path.join(root,'landcover_pa.tif')) as s:
 gg=f.to_crs(s.crs)
 print('bounds',gg.total_bounds,'geom valid',gg.geometry.is_valid.tolist(),'area km2',gg.area.sum()/1e6)
 x,tr=mask(s,[mapping(z) for z in gg.geometry],crop=True,filled=False)
 print(x.shape,tr)
 import numpy as np
 v=x[0].compressed();print(len(v),dict(zip(*np.unique(v,return_counts=True))))
