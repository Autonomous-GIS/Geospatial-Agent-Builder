import geopandas as gpd, os, json
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 print('\n',f)
 try:
  import fiona
  print('layers',fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   x=gpd.read_file(p,layer=lyr)
   print(lyr,'n',len(x),'crs',x.crs,'geom',x.geom_type.value_counts().to_dict(),'cols',list(x.columns))
   print(x.drop(columns='geometry').head(3).to_string(index=False))
 except Exception as e: print('ERR',repr(e))