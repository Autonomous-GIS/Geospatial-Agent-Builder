import json, os
from pathlib import Path
j=json.load(open(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'))
for f in j['features']:
 p=f['properties']
 if p.get('NAME')=='Travis' or p.get('GEOID')=='48453': print(p, f['geometry']['type'],f['geometry']['coordinates'][0][0][:5])
print('crs',j.get('crs'))
