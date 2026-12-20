import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n',f)
 try:
  import fiona
  print(fiona.listlayers(p))
  for l in fiona.listlayers(p):
   x=gpd.read_file(p,layer=l)
   print(l, x.shape, x.crs, x.geom_type.value_counts().to_dict(), x.columns.tolist())
   print(x.drop(columns='geometry').head(3).to_string(index=False))
 except Exception as e: print(type(e).__name__,e)