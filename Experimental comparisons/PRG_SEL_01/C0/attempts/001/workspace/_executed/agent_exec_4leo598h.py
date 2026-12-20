import os,csv,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
rows=list(csv.DictReader((w/'tx_roads_by_county.csv').open()))
p=json.loads((w/'resource_profile.json').read_text())
print('files',[(x.name,x.stat().st_size) for x in [w/'aggregate_roads.py',w/'tx_roads_by_county.csv',w/'resource_profile.json']])
print('rows',len(rows),'unique ids',len({r['county_geoid'] for r in rows}),'range',rows[0]['county_geoid'],rows[-1]['county_geoid'])
print('road count sum',sum(int(r['road_count']) for r in rows), 'profile',p['summary']['total_road_features'])
print('length sum',round(sum(float(r['mapped_road_length_km']) for r in rows),3),'profile',p['summary']['total_mapped_road_length_km'])
print('bad complete counts',[(r['county_geoid'],a) for r in rows for a in ['linearid','fullname','rttyp','mtfcc'] if int(r[a+'_complete_count'])>int(r['road_count'])][:5])
print('sample',rows[0],rows[-1])
print('summary',p['summary'])