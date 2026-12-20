import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 if f.endswith('.gpkg'):
  try:
   x=gpd.read_file(p)
   print('\n',f,x.shape,'CRS',x.crs,'geom',x.geom_type.value_counts().to_dict())
   print(x.columns.tolist()); print(x.head(2).drop(columns='geometry').to_dict('records'))
  except Exception as e: print(f,e)
 elif f.endswith('json'): print(f,open(p).read()[:1500])