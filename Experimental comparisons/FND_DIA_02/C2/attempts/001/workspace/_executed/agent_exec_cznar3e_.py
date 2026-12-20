import os, geopandas as gpd, rasterio, numpy as np
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(p/'counties.geojson')
print(g.columns.tolist())
print(g[g['NAME'].str.contains('Travis',case=False,na=False)].drop(columns='geometry').to_string(index=False))
with rasterio.open(p/'landcover_tx.tif') as ds:
 print('LC tags namespaces',ds.tag_namespaces())
 print('colormap',ds.colormap(1) if ds.count==1 else None)
