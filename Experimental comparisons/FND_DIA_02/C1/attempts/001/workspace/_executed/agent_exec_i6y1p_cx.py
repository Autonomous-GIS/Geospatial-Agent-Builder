import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=json.load(open(p)); print('crs',g.get('crs'))
for f in g['features']:
 if f['properties'].get('NAME')=='Travis' and f['properties'].get('STATEFP')=='48':
  print(f['properties'],f['geometry']['type'],len(str(f['geometry']))); print(f['geometry']['coordinates'][0][0][:5] if f['geometry']['type']=='MultiPolygon' else f['geometry']['coordinates'][0][:5])