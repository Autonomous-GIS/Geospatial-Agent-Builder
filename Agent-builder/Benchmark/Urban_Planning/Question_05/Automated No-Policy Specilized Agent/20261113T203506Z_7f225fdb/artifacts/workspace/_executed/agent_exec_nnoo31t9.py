import geopandas as gpd,os
p=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/bronx_housing_population_allocated.gpkg')
print((p.estimated_residents>=10000).sum())
