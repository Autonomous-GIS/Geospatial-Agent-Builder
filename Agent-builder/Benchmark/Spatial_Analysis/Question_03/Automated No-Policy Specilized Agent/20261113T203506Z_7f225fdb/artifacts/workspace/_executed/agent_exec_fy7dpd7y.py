import os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for f in ['nta_population_brooklyn.gpkg','nta_population_queens.gpkg','schools_brooklyn.gpkg','schools_queens.gpkg']:
 x=gpd.read_file(os.path.join(D,f)); print('\n'+f, x.shape, x.crs); print(list(x.columns));
 print(x.drop(columns='geometry').head(3).to_dict('records'))