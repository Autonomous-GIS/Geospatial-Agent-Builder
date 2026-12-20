import os, pathlib, json, sys
import geopandas as gpd, rasterio
from rasterio import open as rioopen
base=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('versions geopandas',gpd.__version__,'rasterio',rasterio.__version__)
print('gpkg layers')
import fiona
print(fiona.listlayers(base/'roads_az.gpkg'))
for lyr in fiona.listlayers(base/'roads_az.gpkg'):
 with fiona.open(base/'roads_az.gpkg',layer=lyr) as s:
  print(lyr,len(s),s.crs,s.schema, s.bounds)
  print('sample',next(iter(s))['properties'] if len(s) else {})
with rioopen(base/'landcover_az.tif') as ds:
 print('raster',ds.crs,ds.bounds,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.transform,ds.res,ds.tags(),ds.units)
 print('band tags',ds.tags(1))
 print('unique sample counts')
 import numpy as np
 a=ds.read(1)
 vals,counts=np.unique(a,return_counts=True)
 print(list(zip(vals.tolist(),counts.tolist()))[:100])
 counties=gpd.read_file(base/'counties.geojson')
 print('counties',len(counties),counties.crs,counties.columns, counties.total_bounds)
 print(counties[['NAME']].head() if 'NAME' in counties else counties.head())