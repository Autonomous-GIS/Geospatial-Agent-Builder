import fiona,os,geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 print('\n',f, fiona.listlayers(p))
 for lyr in fiona.listlayers(p):
  with fiona.open(p,layer=lyr) as c:
   print(lyr,len(c),c.crs, c.schema)
   for feat in list(c)[:2]:
    props=dict(feat['properties']); geom=feat['geometry']
    print(props, geom['type'] if geom else None)
