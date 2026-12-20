import os, json
p=os.environ['AGENT_DATA_DIR']
print(open(os.path.join(p,'counties.geojson')).read()[:2000])
import fiona
r=os.path.join(p,'roads_pa.gpkg'); print(fiona.listlayers(r))
for l in fiona.listlayers(r):
 with fiona.open(r,layer=l) as src:
  print(l,len(src),src.schema,src.crs)
  print(next(iter(src))['properties'])