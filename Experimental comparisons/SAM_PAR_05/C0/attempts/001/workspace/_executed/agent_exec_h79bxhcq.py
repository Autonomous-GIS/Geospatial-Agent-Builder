import geopandas as gpd, pandas as pd, os
D=os.environ['AGENT_DATA_DIR']
for fn in ['tracts_wa.gpkg','roads_wa.gpkg']:
 p=os.path.join(D,fn); print('\n',fn, gpd.list_layers(p))
 for layer in gpd.list_layers(p).name:
  x=gpd.read_file(p,layer=layer,rows=3); print(x.dtypes); print(x.head(2).to_string()); print(x.crs)
a=pd.read_csv(os.path.join(D,'acs_wa.csv')); print('\nACS',a.shape,a.columns.tolist()); print(a.head().to_string())