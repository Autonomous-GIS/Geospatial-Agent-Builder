import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'nta_population_brooklyn.gpkg')
g=gpd.read_file(p)
print(g.shape, g.crs, g.columns.tolist())
print(g.head(3).drop(columns='geometry').to_string(index=False))
print(g.dtypes.to_string())