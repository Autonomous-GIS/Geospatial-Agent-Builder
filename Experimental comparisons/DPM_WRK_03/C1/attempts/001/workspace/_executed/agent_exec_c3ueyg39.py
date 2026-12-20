import json
from pathlib import Path
p=Path('/tmp/gis_run_hayxiu0j/input/counties.geojson'); g=json.load(open(p));
print(g.keys(), len(g['features']))
for f in g['features']:
 pr=f['properties']
 if 'Broward' in str(pr) or pr.get('GEOID')=='12011' or pr.get('COUNTYFP')=='011': print(pr)
print('example',g['features'][0]['properties'])
