import rasterio, geopandas as gpd, numpy as np, os
from rasterio.mask import mask
from shapely.geometry import mapping
rp=os.path.join(os.environ['AGENT_DATA_DIR'],'elevation_pa.tif'); gp=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=gpd.read_file(gp); geom=g.loc[g.NAME=='Centre'].to_crs('EPSG:4269').geometry.iloc[0]
with rasterio.open(rp) as s:
 a,t=mask(s,[mapping(geom)],crop=True,filled=False)
 v=a[0].compressed(); valid=np.isfinite(v)
 print('crop',a.shape,'transform',t)
 print('pixels',len(v),'finite',valid.sum(),'maskfrac',1-valid.mean())
 v=v[valid]
 print('stats min max mean std percentiles',float(v.min()),float(v.max()),float(v.mean()),float(v.std()),np.percentile(v,[1,5,25,50,75,95,99]).tolist())
 print('sample grid',a[0,::max(1,a.shape[1]//8),::max(1,a.shape[2]//8)])
