import os, json, csv
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
print((base/'epa_2024_interpolation_methods.csv').read_text())
try:
 import rasterio, geopandas as gpd
 print('rasterio',rasterio.__version__,'gpd',gpd.__version__)
 for f in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
  with rasterio.open(base/f) as ds:
   print(f, {'crs':str(ds.crs),'bounds':tuple(ds.bounds),'shape':(ds.height,ds.width),'transform':str(ds.transform),'nodata':ds.nodata,'count':ds.count,'dtype':ds.dtypes,'units':ds.units,'tags':ds.tags()})
 with gpd.read_file(base/'epa_2024_training_sites.gpkg') as g: pass
except Exception as e: print(type(e).__name__,e)
