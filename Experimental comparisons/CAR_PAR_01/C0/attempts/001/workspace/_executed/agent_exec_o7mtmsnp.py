import json, os
p=os.environ['AGENT_DATA_DIR']+'/counties.geojson';j=json.load(open(p));
for f in j['features']:
 if f['properties'].get('STATEFP')=='04' and f['properties'].get('NAME')=='Pima':
  print(f['properties']); print(f['geometry']['type']); print(str(f['geometry'])[:400]); break
