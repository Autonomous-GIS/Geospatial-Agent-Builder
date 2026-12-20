import geopandas as gpd, os, pandas as pd, numpy as np
from pyproj import Geod
base=os.environ['AGENT_DATA_DIR']; p=os.path.join(base,'roads_pa.gpkg')
roads=gpd.read_file(p, where="county_geoid = '42027'")
print('loaded',len(roads),roads.crs,roads.geometry.geom_type.value_counts().to_dict())
# Center boundary
counties=gpd.read_file(os.path.join(base,'counties.geojson'))
boundary=counties[counties.GEOID=='42027']
print('boundary',len(boundary),boundary.total_bounds)
# length in degrees incorrect and geodesic
print('degree sum',roads.length.sum())
geo=roads.to_crs('EPSG:4269') # no, get geodesic WGS84 equivalent, source already WGS84
geod=Geod(ellps='WGS84')
def gl(g): return abs(geod.geometry_length(g))
print('geod sum',roads.geometry.apply(gl).sum()/1000)
proj=roads.to_crs('EPSG:32618')
print('utm sum km',proj.length.sum()/1000)
# clip full geometry to boundary in projected CRS
b=boundary.to_crs('EPSG:32618')
clipped=gpd.clip(proj,b)
print('clip count',len(clipped),'clip km',clipped.length.sum()/1000)
print('feature mean/max', (proj.length/1000).describe().to_dict())