import json,os
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 if f.endswith('json'):
  print(f,open(os.path.join(D,f)).read())
import geopandas as gpd
for f in ['nta_population_brooklyn.gpkg','nta_population_queens.gpkg','schools_brooklyn.gpkg','schools_queens.gpkg']:
 p=os.path.join(D,f); x=gpd.read_file(p)
 print('\n',f, x.shape,x.crs,x.geom_type.value_counts().to_dict(),list(x.columns))
 print(x.head(2).to_string())