import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p,nrows=5); print(df.dtypes); print(df.to_string(index=False))
 elif f.endswith('.geojson'):
  import json
  x=json.load(open(p));print(x.keys(),len(x.get('features',[])));print(x['features'][0])
 elif f.endswith('.gpkg'):
  import geopandas as gpd
  g=gpd.read_file(p,rows=5);print(g.crs,g.columns,g.to_string())