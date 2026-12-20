import rasterio, geopandas as gpd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(root/'landcover_fl.tif') as s:
 print('raster',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.transform,s.bounds)
 print('tags',s.tags())
 print('band tags',s.tags(1))
 print('overview',s.overviews(1))
 import numpy as np
 a=s.read(1,masked=True)
 print('data min/max',a.min(),a.max(),'unique/count')
 vals,cnt=np.unique(a.compressed(),return_counts=True)
 print(list(zip(vals.tolist(),cnt.tolist()))[:100])
g=gpd.read_file(root/'counties.geojson')
print('county',g.crs,g.shape,list(g.columns),g.geom_type.value_counts().to_dict())
print(g.head().to_string())