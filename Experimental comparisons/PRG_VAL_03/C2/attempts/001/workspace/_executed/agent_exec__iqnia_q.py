from pathlib import Path
import os, geopandas as gpd, pandas as pd, numpy as np
from pyproj import CRS, Geod, Proj
D=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(D/'counties.geojson'); p=c[c.GEOID.astype(str).str.zfill(5)=='04019'].copy(); geom=p.geometry.iloc[0]
proj=Proj('EPSG:32612'); minx,miny,maxx,maxy=geom.bounds
coords=[(minx,miny),(minx,maxy),(maxx,miny),(maxx,maxy),((minx+maxx)/2,(miny+maxy)/2)]
f=[]
for x,y in coords:
 z=proj.get_factors(x,y); f.append((x,y,z.meridional_scale,z.parallel_scale,z.areal_scale))
print('factors lon lat meridional parallel areal')
for v in f: print(v)
geod=Geod(ellps='WGS84'); area,per=geod.geometry_area_perimeter(geom)
planar=p.to_crs(32612).geometry.area.iloc[0]
print('Geodesic area km2',abs(area)/1e6,'planar',planar/1e6,'relative pct',(planar/abs(area)-1)*100,'perim km',per/1000)
