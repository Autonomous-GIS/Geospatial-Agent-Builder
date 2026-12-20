import geopandas, shapely, pyproj, pandas, pathlib, os, json
from pyproj import CRS
crs=CRS.from_epsg(26918)
print(json.dumps({'geopandas':geopandas.__version__,'shapely':shapely.__version__,'pyproj':pyproj.__version__,'pandas':pandas.__version__,'crs':crs.name,'axis_units':[(a.name,a.unit_name) for a in crs.axis_info],'area_of_use':crs.area_of_use.name,'area_bounds':crs.area_of_use.bounds},indent=2))
