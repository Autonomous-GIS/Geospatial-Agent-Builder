import os, rasterio, geopandas as gpd, numpy as np
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(D/'counties.geojson')
k=g[g['NAME'].str.lower()=='king']
print('King matches',len(k), k[['GEOID','NAME','STATEFP','COUNTYFP']].to_dict('records'))
with rasterio.open(D/'landcover_wa.tif') as s:
 a=s.read(1,masked=True)
 vals,c=np.unique(a.compressed(),return_counts=True)
 print('lc values',list(zip(vals.tolist(),c.tolist())))
 print('valid pct',100*a.count()/a.size)
with rasterio.open(D/'elevation_wa.tif') as s:
 a=s.read(1,window=rasterio.windows.from_bounds(*k.to_crs(s.crs).total_bounds, transform=s.transform).round_offsets().round_lengths(),masked=True)
 print('dem window',a.shape,'valid',a.count(),'min max',a.min(),a.max(),'quantiles',np.quantile(a.compressed(),[.01,.5,.99]))
