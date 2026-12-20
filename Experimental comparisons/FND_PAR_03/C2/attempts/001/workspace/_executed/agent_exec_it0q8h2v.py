import geopandas as gpd,os,math
from pathlib import Path
from pyproj import Geod
f=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson');f=f[f.STATEFP=='12']
g=Geod(ellps='WGS84')
for _,r in f[f.geom_type=='MultiPolygon'].iterrows():
 a,p=g.geometry_area_perimeter(r.geometry); parts=[abs(g.geometry_area_perimeter(x)[0]) for x in r.geometry.geoms]
 print(r.NAME,round(a/1e6,3),round(sum(parts)/1e6,3),round(abs(a)/sum(parts),8))