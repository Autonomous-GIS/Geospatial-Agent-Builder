import geopandas as gpd, pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_wa.gpkg')
print(gpd.list_layers(p))
g=gpd.read_file(p)
print(g.shape,g.crs,g.columns.tolist(),g.head(2).to_string())
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_wa.csv'))
print(c.shape,c.columns.tolist()); print(c.head(3).to_string())