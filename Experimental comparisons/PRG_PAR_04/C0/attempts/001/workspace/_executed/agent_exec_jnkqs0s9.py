import rasterio, json, os
from pyproj import CRS
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(os.path.join(p,'elevation_pa.tif')) as ds:
 print(ds.tags())
 print(ds.units, ds.descriptions)
g=json.load(open(os.path.join(p,'counties.geojson')))
print(g.get('crs'))
for ft in g['features']:
 if ft['properties'].get('NAME')=='Centre': print(ft['properties'],ft['geometry']['type'], ft['geometry']['coordinates'][0][0][:2] if ft['geometry']['type']=='Polygon' else '')