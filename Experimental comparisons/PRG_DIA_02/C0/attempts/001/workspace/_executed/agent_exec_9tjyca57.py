import json,os
j=json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'));print(j['crs'])