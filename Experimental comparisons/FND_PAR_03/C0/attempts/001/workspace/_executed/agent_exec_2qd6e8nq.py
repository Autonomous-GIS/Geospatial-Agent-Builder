import os,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
print(os.path.getsize(p))
with open(p) as f: d=json.load(f)
print(d.keys(),d.get('crs'),len(d.get('features',[])))
print(d['features'][0].keys(),d['features'][0]['properties'])