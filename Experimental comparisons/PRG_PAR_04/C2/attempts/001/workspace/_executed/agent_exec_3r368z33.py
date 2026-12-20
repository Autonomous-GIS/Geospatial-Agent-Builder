import os,json,pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
j=json.load(open(p))
for f in j['features']:
 pr=f['properties']
 if pr.get('GEOID')=='42027' or (pr.get('NAME','').lower()=='centre' and pr.get('STATEFP')=='42'):
  print(pr, f['geometry']['type'], len(str(f['geometry'])))
  print('bbox', __import__('shapely').geometry.shape(f['geometry']).bounds)
