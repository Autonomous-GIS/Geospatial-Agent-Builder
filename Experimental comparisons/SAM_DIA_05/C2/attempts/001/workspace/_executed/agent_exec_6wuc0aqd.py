import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
for fn in ['tracts_az.gpkg','roads_az.gpkg']:
 path=os.path.join(p,fn)
 print(fn, gpd.list_layers(path))
 for layer in gpd.list_layers(path).name:
  x=gpd.read_file(path,layer=layer,rows=3)
  print(' crs',x.crs,'columns',list(x.columns),'sample',x.drop(columns='geometry').to_dict('records'))
print('county')
import json
with open(os.path.join(p,'counties.geojson')) as f: d=json.load(f)
print(d.keys(), len(d.get('features',[])), d['features'][0]['properties'])