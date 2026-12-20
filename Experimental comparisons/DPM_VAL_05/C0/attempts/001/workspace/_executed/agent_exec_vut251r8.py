import os, geopandas as gpd, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']
print('acs')
df=pd.read_csv(D+'/acs_tx.csv', nrows=4); print(df.to_string()); print(pd.read_csv(D+'/acs_tx.csv',nrows=0).columns.tolist())
print('tract layers')
g=gpd.read_file(D+'/tracts_tx.gpkg'); print(g.shape,g.crs); print(g.columns.tolist()); print(g.head(2).to_string())
c=gpd.read_file(D+'/counties.geojson'); print('county',c.shape,c.crs,c.columns.tolist()); print(c.head().to_string())