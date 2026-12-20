import os,geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for name in ['schools_brooklyn.gpkg','nta_population_brooklyn.gpkg','schools_queens.gpkg','nta_population_queens.gpkg']:
 p=os.path.join(D,name)
 try:
  g=gpd.read_file(p)
  print('\n',name, len(g), g.crs, g.geom_type.value_counts().to_dict())
  print(list(g.columns))
  print(g.drop(columns='geometry').head(3).to_string(index=False))
 except Exception as e: print(type(e).__name__,e)