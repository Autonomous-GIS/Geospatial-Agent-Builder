import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p)); print(d.keys(),len(d.get('features',[]))); print(d['features'][0].keys()); print(d['features'][0].get('properties'))
