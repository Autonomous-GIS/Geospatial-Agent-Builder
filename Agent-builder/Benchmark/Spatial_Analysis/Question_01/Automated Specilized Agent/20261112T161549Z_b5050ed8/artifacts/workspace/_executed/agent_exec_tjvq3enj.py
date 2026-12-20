import os, json, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(D):
 p=os.path.join(D,fn)
 print('\n',fn)
 if fn.endswith('.json'):
  print(open(p).read()[:4000]); continue
 try:
  import fiona
  print('layers',fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   x=gpd.read_file(p,layer=layer)
   print('layer',layer,'shape',x.shape,'crs',x.crs,'geom',x.geom_type.value_counts().to_dict())
   print('cols',[(c,str(x[c].dtype)) for c in x.columns])
   print(x.head(3).to_string(index=False)[:3000])
 except Exception as e: print(type(e).__name__,e)