import geopandas as gpd, os
p=os.environ['AGENT_DATA_DIR']
for f in ['roads_wa.gpkg','tracts_wa.gpkg']:
 path=os.path.join(p,f); print('\n',f)
 print(gpd.list_layers(path))
 for layer in gpd.list_layers(path).name:
  g=gpd.read_file(path,layer=layer,rows=3); print('layer',layer,'crs',g.crs,'cols',g.columns.tolist(),'sample',g.drop(columns='geometry').to_dict('records'))
print('\n counties')
import json
x=json.load(open(os.path.join(p,'counties.geojson'))); print(x['features'][0].keys(),x['features'][0]['properties']); print(len(x['features']))