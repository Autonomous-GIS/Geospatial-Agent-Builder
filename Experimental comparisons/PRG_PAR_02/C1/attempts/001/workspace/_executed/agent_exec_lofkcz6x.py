import rasterio, fiona, os
from rasterio.warp import transform_geom
from shapely.geometry import shape
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with fiona.open(p) as f:
 ft=next(x for x in f if x['properties']['NAME']=='Centre' and x['properties']['STATEFP']=='42')
 g=transform_geom(f.crs,'EPSG:5070',ft['geometry'])
 print(shape(g).bounds)
