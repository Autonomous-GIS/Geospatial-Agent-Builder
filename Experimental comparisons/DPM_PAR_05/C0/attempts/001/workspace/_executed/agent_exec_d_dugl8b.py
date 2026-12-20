import json,os
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(j['crs'])
print([f['properties'] for f in j['features'] if f['properties'].get('GEOID')=='53033'])