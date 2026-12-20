import os, json
p=os.environ['AGENT_DATA_DIR']
print(os.path.getsize(p+'/counties.geojson'),os.path.getsize(p+'/landcover_fl.tif'))
with open(p+'/counties.geojson') as f: d=json.load(f)
print(d.keys(),len(d.get('features',[])))
for ft in d['features']:
 print(ft['properties'])
 if 'Miami-Dade' in str(ft['properties']): print(ft['geometry']['type'])