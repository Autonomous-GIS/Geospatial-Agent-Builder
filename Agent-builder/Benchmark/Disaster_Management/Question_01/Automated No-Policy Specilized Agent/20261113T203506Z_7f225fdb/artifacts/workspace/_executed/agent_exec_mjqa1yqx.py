import geopandas as gpd, os, fiona
base=os.environ['AGENT_DATA_DIR']
for fn in ['lancaster_2020_population_tracts.gpkg','schools_lancaster_2021.gpkg']:
 g=gpd.read_file(os.path.join(base,fn)); print('\n',fn,len(g),g.crs,list(g.columns),g.geom_type.value_counts().to_dict()); print(g.drop(columns='geometry').head(5).to_string(index=False)); print('bounds',g.total_bounds)
