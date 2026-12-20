import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_pa.gpkg')
g=gpd.read_file(p)
print(g.shape, g.crs, g.columns.tolist()); print(g.dtypes.to_string()); print(g.head(2).to_string())