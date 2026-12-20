import geopandas as gpd, pandas as pd, os
root=os.environ['AGENT_DATA_DIR']
for f in ['tracts_wa.gpkg','roads_wa.gpkg']:
 p=os.path.join(root,f)
 import pyogrio
 print(f,pyogrio.list_layers(p))
 for lyr in pyogrio.list_layers(p)[:,0]:
  x=gpd.read_file(p,layer=lyr,rows=3)
  print(lyr, x.shape, x.crs, x.columns.tolist()); print(x.drop(columns='geometry').head(3).to_string(index=False))
print(pd.read_csv(os.path.join(root,'acs_wa.csv'),nrows=5).to_string(index=False));print(pd.read_csv(os.path.join(root,'acs_wa.csv')).columns.tolist())