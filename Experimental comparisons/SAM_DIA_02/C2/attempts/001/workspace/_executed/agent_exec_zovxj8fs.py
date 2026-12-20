import json,pathlib,os
j=json.load(open(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson')); print(j.get('crs')); print(j['features'][0]['geometry']['coordinates'][0][0][:3])