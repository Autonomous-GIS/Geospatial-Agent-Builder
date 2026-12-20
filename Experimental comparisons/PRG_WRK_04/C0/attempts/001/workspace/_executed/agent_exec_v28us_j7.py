import json,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson');d=json.load(open(p));print(d.get('crs')); print(d['features'][0]['geometry']['coordinates'][0][:2])