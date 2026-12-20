import json, os, collections
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
S=json.load(open(D/'web_service_features.geojson'))['features']; M=json.load(open(D/'web_map_features.geojson'))['features']
for label,F in [('service',S),('map',M)]:
 print(label,'id distinct',len(set(f['properties'].get('web_id') for f in F)),'ATS distinct',len(set(f['properties'].get('ATS') for f in F)))
 for k in ['ATS','Building_C','Location_C','web_id']:
  c=collections.Counter(f['properties'].get(k) for f in F)
  print(k,'dupe vals',[(x,n) for x,n in c.items() if n>1][:10], 'null',sum(x is None for x in c))
s={f['properties']['web_id']:f for f in S}; m={f['properties']['web_id']:f for f in M}
print('id sets: service only',len(s.keys()-m.keys()), sorted(s.keys()-m.keys()))
print('map only',len(m.keys()-s.keys()),sorted(m.keys()-s.keys()))
print('matched ids',len(s.keys()&m.keys()))
for i in sorted(s.keys()&m.keys()):
 a=s[i]; b=m[i]
 if a!=b:
  print('\nDIFF',i)
  print('S',a)
  print('M',b)
