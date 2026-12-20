import json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p));print(d.keys(),len(d['features']));print(d['features'][0]['properties']);
for f in d['features']:
 pr=f['properties']
 if 'Centre' in str(pr): print(pr)
