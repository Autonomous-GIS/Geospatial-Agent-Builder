import os, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']
p=os.path.join(D,'acs_fl.csv')
print('size',os.path.getsize(p))
df=pd.read_csv(p,nrows=5); print(df.to_string()); print('columns',list(df.columns))
g=os.path.join(D,'counties.geojson')
with open(g) as f: dat=json.load(f)
print('geojson keys',dat.keys(),'feature count',len(dat.get('features',[])))
print('props',dat['features'][0].get('properties')); print('geom',dat['features'][0].get('geometry',{}).get('type'))
try:
 import geopandas as gpd
 print('geopandas',gpd.__version__)
 gp=os.path.join(D,'tracts_fl.gpkg')
 print('layers',gpd.io.file.fiona.listlayers(gp))
except Exception as e: print(type(e),e)