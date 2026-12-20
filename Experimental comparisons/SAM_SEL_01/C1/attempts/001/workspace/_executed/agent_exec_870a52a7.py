import os, pandas as pd, importlib.util
root=os.environ['AGENT_DATA_DIR']
print('csv size',os.path.getsize(root+'/acs_wa.csv'),'gpkg',os.path.getsize(root+'/tracts_wa.gpkg'))
df=pd.read_csv(root+'/acs_wa.csv',nrows=4)
print(df.columns.tolist()); print(df.to_string(index=False))
for p in ['geopandas','libpysal','esda','shapely','pyogrio','fiona']:
 print(p, bool(importlib.util.find_spec(p)))
import geopandas as gpd
p=root+'/tracts_wa.gpkg'; print(gpd.list_layers(p))