import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p, rows=3); print(g.crs, g.columns.tolist()); print(g.head().to_string())
for f in ['hospitals.csv','acs_az.csv']:
 x=os.path.join(os.environ['AGENT_DATA_DIR'],f); d=pd.read_csv(x,nrows=5); print('\n',f,d.columns.tolist()); print(d.to_string(index=False))