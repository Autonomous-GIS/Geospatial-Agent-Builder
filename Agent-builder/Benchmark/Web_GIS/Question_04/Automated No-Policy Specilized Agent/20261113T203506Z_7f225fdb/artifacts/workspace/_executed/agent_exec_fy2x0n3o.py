import json,os,collections,math
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); S=json.load(open(D/'web_service_features.geojson'))['features']; M=json.load(open(D/'web_map_features.geojson'))['features']
s={f['properties']['ATS']:f for f in S}; m={f['properties']['ATS']:f for f in M}
print('same ATS matched',len(s.keys()&m.keys()),'service only',len(s.keys()-m.keys()),'map-only',len(m.keys()-s.keys()))
propdiff=[]; geomdiff=[]; coord_incons=[]; iddiff=[]
for k in s.keys()&m.keys():
 a,b=s[k],m[k]
 for field in set(a['properties'])|set(b['properties']):
  if a['properties'].get(field)!=b['properties'].get(field): propdiff.append((k,field,a['properties'].get(field),b['properties'].get(field)))
 if a['geometry']!=b['geometry']: geomdiff.append((k,a['geometry'],b['geometry']))
for label,F in [('service',S),('map',M)]:
 for f in F:
  p=f['properties']; x,y=f['geometry']['coordinates'];
  if abs(x-p['Longitude'])>1e-8 or abs(y-p['Latitude'])>1e-8: coord_incons.append((label,p['ATS'],x,y,p['Longitude'],p['Latitude']))
print('property diffs',len(propdiff),propdiff[:10], 'geometry diffs',len(geomdiff),geomdiff[:2], 'coordinate mismatches',len(coord_incons),coord_incons[:10])
print('\nService-only records:')
for k in sorted(s.keys()-m.keys()):
 f=s[k]; print(k, f['properties']['web_id'],f['properties']['Building_C'],f['properties']['Location_C'],f['properties']['Name'],f['geometry']['coordinates'])
print('all schemas')
for label,F in [('S',S),('M',M)]:
 print(label, set(tuple(f['properties'].keys()) for f in F), collections.Counter(f['geometry']['type'] for f in F))
