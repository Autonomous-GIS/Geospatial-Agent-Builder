# repeat tract geometry checks succinctly
import geopandas as gpd,os
from shapely.ops import unary_union
root=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(root,'tracts_wa.gpkg'),layer='tracts',where="STATEFP='53' AND COUNTYFP='033'").to_crs(32610)
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="GEOID='53033'").to_crs(32610)
u=t.geometry.union_all(); cu=c.geometry.union_all()
print('tract area sum/union km2',t.area.sum()/1e6,u.area/1e6,'county',cu.area/1e6)
print('tract coverage of county',u.intersection(cu).area/cu.area,'tract outside county km2',u.difference(cu).area/1e6,'valid',t.geometry.is_valid.value_counts().to_dict())
# candidates pairwise tract overlap area sum, via self overlay
x=gpd.overlay(t[['GEOID','geometry']],t[['GEOID','geometry']],how='intersection',keep_geom_type=True)
x=x[x.GEOID_1<x.GEOID_2]
print('overlap pairs',len(x),'area km2',x.area.sum()/1e6,'max',x.area.max()/1e6 if len(x) else 0)
