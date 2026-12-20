import geopandas as gpd,pandas as pd, os, json
D=os.environ['AGENT_DATA_DIR']
for fn in ['tracts_wa.gpkg','roads_wa.gpkg']:
 p=os.path.join(D,fn); print('\n',fn, gpd.list_layers(p))
 g=gpd.read_file(p, rows=3); print(g.crs, g.shape, g.columns.tolist()); print(g.head(2).to_string())
a=pd.read_csv(os.path.join(D,'acs_wa.csv'),nrows=5)
print('\nACS',a.columns.tolist());print(a.to_string(index=False))