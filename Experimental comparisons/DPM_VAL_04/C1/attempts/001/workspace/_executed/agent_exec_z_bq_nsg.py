import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p, rows=5)
print(g.crs, g.shape, g.columns.tolist()); print(g.dtypes); print(g.head().to_string())
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv'))
print('\nCSV',c.shape,c.columns.tolist()); print(c.dtypes); print(c.head().to_string())