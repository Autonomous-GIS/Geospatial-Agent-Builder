import os, json
import rasterio, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['elevation_tx.tif','landcover_tx.tif']:
 with rasterio.open(base/f) as ds:
  print('\n',f)
  print('crs',ds.crs,'bounds',ds.bounds,'size',ds.width,ds.height,'count',ds.count,'dtype',ds.dtypes,'nodata',ds.nodata,'res',ds.res,'transform',ds.transform)
  print('units',ds.units,'descriptions',ds.descriptions,'scales',ds.scales,'offsets',ds.offsets)
  print('tags',ds.tags())
g=gpd.read_file(base/'counties.geojson')
print('\nvector',len(g),g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist())
print(g[g.astype(str).apply(lambda c: c.str.contains('Travis',case=False)).any(axis=1)].to_string(index=False)[:3000])
