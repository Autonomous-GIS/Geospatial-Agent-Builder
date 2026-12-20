import os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with open(p) as f: x=json.load(f)
print(x.keys(),len(x['features']))
for a in x['features']:
 props=a['properties']
 if any('centre' in str(v).lower() for v in props.values()): print(props)
