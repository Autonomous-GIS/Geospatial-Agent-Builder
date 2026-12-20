import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); print(len(d['features'])); print(d['features'][0].keys()); print(d['features'][0]['properties']); print([f['properties'] for f in d['features'] if 'Centre' in str(f['properties'])][:3])