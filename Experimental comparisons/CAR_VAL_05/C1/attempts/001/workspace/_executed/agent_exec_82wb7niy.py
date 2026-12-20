import json, pathlib, os, collections
j=json.load(open(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
print('features',len(j['features']))
print(collections.Counter(f['properties']['STATEFP'] for f in j['features']))
for st in sorted(set(f['properties']['STATEFP'] for f in j['features'])):
 fs=[f for f in j['features'] if f['properties']['STATEFP']==st]
 print(st,len(fs),[(f['properties']['GEOID'],f['properties']['NAME']) for f in fs[:5]])
