import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
print(os.path.getsize(p))
d=json.load(open(p)); print(d.keys(),len(d['features']))
print(d.get('crs')); print(d['features'][0].keys()); print(d['features'][0]['properties']); print(d['features'][0]['geometry']['type'])