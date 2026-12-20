import os, rasterio, geopandas as gpd, numpy as np
from rasterio.mask import mask
from rasterio.features import geometry_mask
from shapely.geometry import mapping
D=os.environ['AGENT_DATA_DIR']; r=rasterio.open(os.path.join(D,'landcover_pa.tif'))
c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.GEOID=='42027'].to_crs(r.crs)
print('county geom',c.geometry.iloc[0].geom_type,c.geometry.iloc[0].bounds)
a, tr=mask(r,[mapping(c.geometry.iloc[0])],crop=True,all_touched=False)
vals,cts=np.unique(a[0][a[0]!=r.nodata],return_counts=True);print('shape',a.shape,'transform',tr); print(list(zip(vals.tolist(),cts.tolist())))
