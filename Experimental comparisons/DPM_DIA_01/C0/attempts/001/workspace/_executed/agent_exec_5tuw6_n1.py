import geopandas as gpd, os, json, fiona
p=os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'
print(fiona.listlayers(p))
for lyr in fiona.listlayers(p):
 with fiona.open(p,layer=lyr) as s:
  print(lyr,len(s),s.schema,s.crs)
print('counties size',os.path.getsize(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))
