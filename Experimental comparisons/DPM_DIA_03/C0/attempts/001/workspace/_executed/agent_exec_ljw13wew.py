import json,os
x=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(x.get('crs'))
for f in x['features']:
 if 'Centre' in f['properties'].get('NAME','') or f['properties'].get('STATEFP')=='42':
  if f['properties'].get('NAME')=='Centre': print(f['properties'],f['geometry']['type'])
