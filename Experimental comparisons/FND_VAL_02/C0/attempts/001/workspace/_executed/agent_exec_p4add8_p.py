import fiona, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as src:
  print(l, len(src), src.schema, src.crs)
  print('bounds',src.bounds)
  for i,feat in enumerate(src):
   print(dict(feat['properties']));
   if i>=2:break
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: d=json.load(f)
print('county geojson',len(d['features']),d.get('crs'))
print(d['features'][0].keys(),d['features'][0]['properties'],d['features'][0]['geometry']['type'])