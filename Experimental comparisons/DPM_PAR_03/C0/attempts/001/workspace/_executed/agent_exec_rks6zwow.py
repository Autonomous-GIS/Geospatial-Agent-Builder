import os, pandas as pd, geopandas as gpd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
print(pd.read_csv(D/'acs_az.csv', nrows=5).to_string())
print(pd.read_csv(D/'acs_az.csv').shape)
import fiona
print(fiona.listlayers(D/'tracts_az.gpkg'))
for l in fiona.listlayers(D/'tracts_az.gpkg'):
 with fiona.open(D/'tracts_az.gpkg',layer=l) as src:
  print(l,len(src),src.schema,src.crs)
  for i,x in enumerate(src):
   if i==3:break
   print(dict(x['properties']))