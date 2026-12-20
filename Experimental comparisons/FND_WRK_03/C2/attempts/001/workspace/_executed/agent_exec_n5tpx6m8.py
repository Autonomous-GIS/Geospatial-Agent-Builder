import os, geopandas as gpd, pandas as pd, rasterio, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
ct=gpd.read_file(D/'counties.geojson'); print(ct[ct.STATEFP.astype(str).str.zfill(2)=='42'][['GEOID','NAME','STATEFP','COUNTYFP']].head(10).to_string(index=False)); print('PA county count',sum(ct.STATEFP.astype(str).str.zfill(2)=='42'))
pc=pd.read_csv(D/'county_population.csv',dtype={'GEOID':str,'state_fips':str,'county_fips':str}); print(pc[pc.state_name=='Pennsylvania'].shape,pc[pc.state_name=='Pennsylvania'].head().to_string(index=False),pc[pc.state_name=='Pennsylvania'].tail().to_string(index=False))
# hist raster in county PA via rasterized mask
from rasterio.features import geometry_mask
pa=ct[ct.STATEFP.astype(str).str.zfill(2)=='42'].to_crs('EPSG:5070')
with rasterio.open(D/'landcover_pa.tif') as r:
 mask=geometry_mask(pa.geometry, out_shape=(r.height,r.width),transform=r.transform,invert=True)
 a=r.read(1,masked=False)
 vals,cnt=np.unique(a[mask],return_counts=True)
 print('hist',list(zip(vals.tolist(),cnt.tolist())),'masked size',mask.sum())
