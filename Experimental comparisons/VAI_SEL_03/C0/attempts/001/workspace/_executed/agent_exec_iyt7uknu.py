import geopandas as gpd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
g=gpd.read_file(p, rows=5)
print(g.crs, g.columns.tolist(), g.dtypes.to_string()); print(g.drop(columns='geometry').to_string(index=False))