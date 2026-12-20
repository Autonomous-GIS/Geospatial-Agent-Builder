import os,pandas as pd, numpy as np, geopandas as gpd
from pyproj import CRS, Transformer
from shapely import wkt
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(D/'facilities_brooklyn.csv',low_memory=False)
print(df.geometry.iloc[0])
for epsg in [2263,32118,26918,3857]:
 try:
  tr=Transformer.from_crs(epsg,4326,always_xy=True)
  x,y=tr.transform(989713.4305129051,189399.48395442963)
  print(epsg,x,y,'delta',x-df.longitude.iloc[0],y-df.latitude.iloc[0])
 except Exception as e: print(epsg,type(e).__name__,e)
try:
 gdf=gpd.read_file(D/'nta_brooklyn.gpkg')
 print('NTA crs',gdf.crs,'bounds',gdf.total_bounds,'valid',gdf.is_valid.all())
except Exception as e: print('read fail',repr(e))