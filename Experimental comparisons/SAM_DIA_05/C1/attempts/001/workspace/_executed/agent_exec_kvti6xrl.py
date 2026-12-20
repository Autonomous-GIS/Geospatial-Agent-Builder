import os, json
from pathlib import Path
import geopandas as gpd
p=Path(os.environ['AGENT_DATA_DIR'])
for fn in ['tracts_az.gpkg','roads_az.gpkg']:
 print('\n',fn, gpd.list_layers(p/fn))
 for layer in gpd.list_layers(p/fn).name:
  g=gpd.read_file(p/fn,layer=layer,rows=3)
  print(layer,'crs=',g.crs,'cols=',list(g.columns),'geom=',g.geom_type.tolist())
  print(g.drop(columns='geometry').to_dict('records'))
print('counties')
import json
j=json.load(open(p/'counties.geojson')); print(j.keys(),len(j['features'])); print(j['features'][0]['properties'])
