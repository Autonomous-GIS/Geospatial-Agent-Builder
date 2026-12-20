import shapely, rasterio, fiona, pyproj
print(shapely.__version__,rasterio.__version__,fiona.__version__,pyproj.__version__)
try:
 from shapely.strtree import STRtree
 print('strtree yes')
except Exception as e: print(e)
import fiona
with fiona.open('/tmp/gis_run_6gaj9k3t/input/tracts_az.gpkg') as s: print(s.driver,s.schema['geometry'])