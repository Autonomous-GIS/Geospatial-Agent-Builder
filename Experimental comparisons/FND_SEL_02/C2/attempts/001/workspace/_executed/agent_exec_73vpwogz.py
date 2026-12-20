import os, numpy as np, rasterio, geopandas as gpd
from pathlib import Path
from collections import Counter
p=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(p/'landcover_fl.tif') as ds:
 a=ds.read(1,masked=True)
 vals,c=np.unique(a.compressed(),return_counts=True)
 print('classes',list(zip(vals.tolist(),c.tolist())))
g=gpd.read_file(p/'counties.geojson')
print(g[g.NAME.isin(['Miami-Dade','Broward','Palm Beach'])][['GEOID','NAME','CENSUSAREA']].to_string(index=False))
