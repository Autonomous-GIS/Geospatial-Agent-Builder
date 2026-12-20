import fiona, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
print(fiona.listlayers(p))
for lyr in fiona.listlayers(p):
 with fiona.open(p,layer=lyr) as s:
  print(lyr,len(s),s.schema,s.crs,s.bounds)
