import os, pathlib, pandas as pd, hashlib, json, importlib.metadata as md
from collections import Counter
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
csv=root/'acs_fl.csv'; gpkg=root/'tracts_fl.gpkg'
df=pd.read_csv(csv, dtype='string', nrows=5)
print('CSV cols',df.columns.tolist()); print(df.to_string(index=False)); print('csv size',csv.stat().st_size)
print('hashes', {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [csv,gpkg]})
for p in ['pandas','geopandas','shapely','pyogrio','fiona']:
 try: print(p,md.version(p))
 except: pass
import fiona
print('layers',fiona.listlayers(gpkg))
for layer in fiona.listlayers(gpkg):
 with fiona.open(gpkg,layer=layer) as s:
  print('layer',layer,'count',len(s),'schema',s.schema,'crs',s.crs,'bounds',s.bounds)
