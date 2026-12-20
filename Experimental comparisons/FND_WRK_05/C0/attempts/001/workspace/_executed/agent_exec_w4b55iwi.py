import fiona, os, geopandas as gpd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_az.gpkg'); print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as x: print(l,len(x),x.schema,x.crs)
