import json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); print(d.keys(),d.get('crs')); print(len(d['features']));
for f in d['features']:
 props=f['properties']
 if any('Coconino' in str(v) for v in props.values()): print(props, f['geometry']['type'], len(str(f['geometry'])))
