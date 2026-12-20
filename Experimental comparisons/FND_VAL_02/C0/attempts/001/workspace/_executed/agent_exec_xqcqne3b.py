import json, os, collections
from shapely.geometry import shape
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
d=json.load(open(p))
for f in d['features']:
 if f['properties']['GEOID']=='53033' or (f['properties']['STATEFP']=='53'):
  print(f['properties']['GEOID'],f['properties']['NAME'],f['geometry']['type'])

import fiona
roads=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')
with fiona.open(roads) as src:
 c=collections.Counter(x['properties']['county_geoid'] for x in src)
 print('total geoid',len(c),'king',c['53033'],'null',c[None], 'most',c.most_common(5))