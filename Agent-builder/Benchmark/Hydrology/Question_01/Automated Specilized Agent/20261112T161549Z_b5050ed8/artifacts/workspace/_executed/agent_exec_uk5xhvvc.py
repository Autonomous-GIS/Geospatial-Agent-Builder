import os, geopandas as gpd, rasterio, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'H02_regional.gpkg'); p=g[g.huc8=='02050306'].iloc[0]
print('parent_huc8 source load',p.loaddate,pd.to_datetime(int(p.loaddate),unit='ms',utc=True).isoformat())
h=g[g.huc12.notna() & g.huc12.astype(str).str.startswith('02050306')]
print('huc12 load date counts',h.groupby('loaddate').size().to_dict())
with rasterio.open(D/'H01_lancaster_dem.tif') as ds:
 print('DEM tags',ds.tags())
 print('DEM band tags',ds.tags(1))
 print('DEM units',ds.units,'scales',ds.scales,'offsets',ds.offsets)
