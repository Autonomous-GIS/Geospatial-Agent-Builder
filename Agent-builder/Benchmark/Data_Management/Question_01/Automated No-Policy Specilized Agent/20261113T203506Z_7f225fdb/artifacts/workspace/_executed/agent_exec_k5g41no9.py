import pandas as pd, os, json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
csv=D/'facilities_brooklyn.csv'
df=pd.read_csv(csv, nrows=5)
print('CSV sample columns',list(df.columns))
print(df.head(3).to_string(index=False))
print('types',df.dtypes.astype(str).to_dict())
print('size rows via lines',sum(1 for _ in open(csv,encoding='utf-8',errors='replace'))-1)
try:
 import geopandas as gpd, fiona
 p=D/'schools_brooklyn.gpkg'
 print('GPKG layers',fiona.listlayers(p))
 for l in fiona.listlayers(p):
  g=gpd.read_file(p,layer=l)
  print('layer',l,'rows',len(g),'crs',g.crs,'geom',g.geom_type.value_counts().to_dict(),'columns',[(c,str(g[c].dtype)) for c in g.columns])
  print(g.head(3).to_string(index=False))
except Exception as e: print(type(e).__name__,str(e))