import os,pandas as pd, geopandas as gpd
r=os.environ['AGENT_DATA_DIR']
for f in os.listdir(r):
 p=os.path.join(r,f)
 print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  d=pd.read_csv(p,nrows=4); print(d.columns.tolist()); print(d.to_string(index=False)[:1000])
 elif f.endswith('.gpkg'):
  x=gpd.read_file(p,rows=2); print(x.crs,x.columns.tolist(),x.head().to_string(index=False)[:1000])
 elif f.endswith('.geojson'):
  x=gpd.read_file(p,rows=2); print(x.crs,x.columns.tolist(),x.head().to_string(index=False)[:1000])