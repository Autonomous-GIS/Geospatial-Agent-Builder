import json,os
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(j.get('crs'))
for f in j['features']:
 if f['properties']['STATEFP']=='53':
  print(f['properties']['NAME'],f['properties']['GEOID']); break
print('nwa',sum(f['properties']['STATEFP']=='53' for f in j['features']))