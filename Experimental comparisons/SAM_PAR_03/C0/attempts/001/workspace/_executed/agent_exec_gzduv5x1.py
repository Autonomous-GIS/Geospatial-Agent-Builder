import geopandas as gpd, pandas as pd, os, sqlite3
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(p+'/tracts_az.gpkg')
h=pd.read_csv(p+'/hospitals.csv')
print('tract',g.shape,g.crs,g.columns.tolist())
print(g.head(3).to_string())
print('hosp',h.shape,h.columns.tolist())
print(h.head(5).to_string())
print(h.dtypes.to_string())