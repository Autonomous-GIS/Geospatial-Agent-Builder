import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); print(len(d['features'])); print(d['features'][0]['properties']);
for f in d['features']:
 props=f['properties'];
 if any('miami' in str(v).lower() for v in props.values()): print(props)
