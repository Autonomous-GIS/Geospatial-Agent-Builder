import json,os,collections
D=os.environ['AGENT_DATA_DIR']; fs=json.load(open(os.path.join(D,'web_service_features.geojson')))['features']
for key in ['Building_C','Location_C','Name','geometry']:
 c=collections.defaultdict(list)
 for f in fs:
  if key=='geometry': k=tuple(f['geometry']['coordinates'])
  else: k=f['properties'][key]
  c[k].append(f['properties']['ATS'])
 dup=[(k,v) for k,v in c.items() if len(v)>1]
 print(key,'dup groups',len(dup),dup[:12])
print('geographic distribution')
c=collections.Counter(f['properties']['Geographic'] for f in fs); print(c)
print('service-only details')
mb={f['properties']['ATS'] for f in json.load(open(os.path.join(D,'web_map_features.geojson')))['features']}
for f in fs:
 p=f['properties']
 if p['ATS'] not in mb: print(p['web_id'],p['ATS'],p['Name'],p['Building_C'],p['Location_C'],p['Geographic'], p['Latitude'],p['Longitude'])
