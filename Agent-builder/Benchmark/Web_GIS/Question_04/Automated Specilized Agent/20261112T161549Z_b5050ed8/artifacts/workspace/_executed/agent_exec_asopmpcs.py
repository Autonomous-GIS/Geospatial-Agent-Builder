import json,os,collections
D=os.environ['AGENT_DATA_DIR']
A=json.load(open(os.path.join(D,'web_service_features.geojson')))['features']
B=json.load(open(os.path.join(D,'web_map_features.geojson')))['features']
for name,fs in [('service',A),('map',B)]:
 print(name,len(fs))
 for k in ['web_id','ATS','Building_C','Location_C','Name']:
  vals=[f['properties'].get(k) for f in fs]
  c=collections.Counter(vals)
  print(k,'unique',len(c),'duplicates',[(v,n) for v,n in c.items() if n>1][:20], 'nulls',sum(x is None for x in vals))
idsA={f['properties']['web_id']:f for f in A}; idsB={f['properties']['web_id']:f for f in B}
print('by web_id', 'only_service', sorted(idsA.keys()-idsB.keys()), 'only_map',sorted(idsB.keys()-idsA.keys()))
# ATS compare
atsA=collections.defaultdict(list); atsB=collections.defaultdict(list)
for f in A: atsA[f['properties']['ATS']].append(f)
for f in B: atsB[f['properties']['ATS']].append(f)
print('ATS only service', sorted(set(atsA)-set(atsB)))
print('ATS only map',sorted(set(atsB)-set(atsA)))
print('shared ATS differing counts',[(k,len(atsA[k]),len(atsB[k])) for k in set(atsA)&set(atsB) if len(atsA[k])!=len(atsB[k])])
