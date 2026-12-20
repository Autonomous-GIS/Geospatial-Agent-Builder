import json,os
p=os.environ['AGENT_DATA_DIR']+'/counties.geojson'
g=json.load(open(p)); print(g.get('crs')); print([(f['properties']['NAME'],f['properties']['STATEFP']) for f in g['features'] if f['properties']['NAME']=='Centre'])
for f in g['features']:
 if f['properties']['NAME']=='Centre': print(f['geometry']['type'],str(f['geometry']['coordinates'])[:200])