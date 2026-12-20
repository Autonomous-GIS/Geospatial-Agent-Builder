import json,os
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(j.keys(),len(j['features']))
for ft in j['features'][:2]: print(ft['properties'])