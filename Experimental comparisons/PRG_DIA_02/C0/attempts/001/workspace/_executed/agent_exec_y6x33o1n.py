from pyproj import Geod
import os,json
from shapely.geometry import shape
f=next(x for x in json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))['features'] if x['properties'].get('GEOID')=='53033')
g=shape(f['geometry']); area,_=Geod(ellps='GRS80').geometry_area_perimeter(g); print(abs(area)/2589988.110336, f['properties']['CENSUSAREA'], abs(area)/2589988.110336/f['properties']['CENSUSAREA']-1)