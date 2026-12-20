import json,os
p=os.environ['AGENT_DATA_DIR']+'/counties.geojson'
d=json.load(open(p));
for f in d['features']:
 pr=f['properties']
 if pr.get('NAME')=='Centre' and pr.get('STATEFP')=='42':
  print(pr, f['id'],f['geometry']['type'],len(str(f['geometry'])))
with __import__('rasterio').open(os.environ['AGENT_DATA_DIR']+'/elevation_pa.tif') as ds:
 print('tags',ds.tags(), ds.tags(1)); print('unit',ds.units, 'descriptions',ds.descriptions)
