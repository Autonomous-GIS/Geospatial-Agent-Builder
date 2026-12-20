import json,os
G=json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))
for f in G['features']:
 if f['properties'].get('NAME')=='King' and f['properties'].get('STATEFP')=='53':
  print(f['properties'], f['geometry']['type'])
  coords=f['geometry']['coordinates']
  print('coordinate sample',str(coords[0][0][:3])[:500])