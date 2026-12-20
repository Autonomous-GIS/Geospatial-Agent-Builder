import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with open(p) as f: x=json.load(f)
print(x.keys(),len(x.get('features',[])))
print(x['features'][0]['properties'])