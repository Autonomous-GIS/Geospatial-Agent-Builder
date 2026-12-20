import geopandas as gpd, os, fiona
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as s: print(l,len(s),s.schema,s.crs)
