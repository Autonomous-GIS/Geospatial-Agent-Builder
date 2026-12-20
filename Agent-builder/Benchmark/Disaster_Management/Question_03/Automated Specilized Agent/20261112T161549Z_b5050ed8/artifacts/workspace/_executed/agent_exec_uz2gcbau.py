import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['ida_2021_lancaster_footprint.gpkg','lancaster_2020_population_tracts.gpkg']:
 g=gpd.read_file(os.path.join(D,f));print(f,g.crs);print(g.to_crs(26918).total_bounds)