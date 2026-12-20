import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
g=json.load(open(p)); print(len(g['features'])); print(g['features'][0]['properties'])