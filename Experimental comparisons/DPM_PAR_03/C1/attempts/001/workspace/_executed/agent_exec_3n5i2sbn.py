import os, geopandas as gpd, pandas as pd
root=os.environ['AGENT_DATA_DIR']
p=os.path.join(root,'tracts_az.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p, rows=5)
print(g.dtypes); print(g.drop(columns='geometry').to_string(index=False)); print(g.crs)
csv=os.path.join(root,'acs_az.csv')
a=pd.read_csv(csv,nrows=5,dtype='string')
print('ACS cols', a.columns.tolist()); print(a.to_string(index=False)); print('size',os.path.getsize(csv))