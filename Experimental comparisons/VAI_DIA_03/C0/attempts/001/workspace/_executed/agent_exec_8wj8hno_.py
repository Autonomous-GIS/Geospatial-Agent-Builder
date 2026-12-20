import os, fiona
root=os.environ['AGENT_DATA_DIR']
for f in os.listdir(root):
 p=os.path.join(root,f); print('\n',f)
 if f.endswith('.gpkg'):
  print(fiona.listlayers(p));
  for l in fiona.listlayers(p):
   with fiona.open(p,layer=l) as s: print(l,len(s),s.crs,s.schema)
 else:
  with fiona.open(p) as s: print(len(s),s.crs,s.schema); print(next(iter(s))['properties'])