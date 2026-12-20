import geopandas as gpd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 print('\n',f)
 try:
  x=gpd.read_file(p)
  print(x.shape,x.crs, list(x.columns))
  print(x.head(3).to_string())
 except Exception as e: print(type(e).__name__,e)