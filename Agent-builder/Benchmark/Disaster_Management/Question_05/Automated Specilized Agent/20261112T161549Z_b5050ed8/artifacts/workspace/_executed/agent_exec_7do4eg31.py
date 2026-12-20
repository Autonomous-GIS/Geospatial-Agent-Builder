import os, math, json
import geopandas as gpd
from pathlib import Path
from shapely.ops import unary_union
from shapely.validation import make_valid
from pyproj import Geod
D=Path(os.environ['AGENT_DATA_DIR']);
flood=gpd.read_file(D/'D02_regional.gpkg'); tr=gpd.read_file(D/'lancaster_2020_population_tracts.gpkg')
# Normalize invalid map geometries for the overlay; retain source set unchanged on disk.
flood['geometry']=flood.geometry.apply(lambda x: x if x.is_valid else make_valid(x))
# only Lancaster County FIRMs in this regional file; field's FIPS-style ID checked against tract county FIPS.
lan=flood[flood.DFIRM_ID=='42071C']
# Any A/AE is mapped special flood hazard area (SFHA) screen; separately retain X subtype breakdown.
sfha=unary_union(lan.loc[lan.FLD_ZONE.isin(['A','AE']),'geometry'].tolist())
all_lan=unary_union(lan.geometry.tolist())
# GeoJSON polygon geodesic area, km2; Geod handles multipart/holes.
geod=Geod(ellps='GRS80')
def area_km2(g):
 if g is None or g.is_empty: return 0.0
 if g.geom_type=='Polygon':
  a,_=geod.geometry_area_perimeter(g); return abs(a)/1e6
 if g.geom_type in ('MultiPolygon','GeometryCollection'):
  return sum(area_km2(x) for x in g.geoms)
 return 0.0
print('map count all',len(flood),'Lancaster features',len(lan),'Lancaster invalid repaired',int((~gpd.read_file(D/'D02_regional.gpkg').geometry.is_valid & (gpd.read_file(D/'D02_regional.gpkg').DFIRM_ID=='42071C')).sum()))
print('Lancaster zone counts',lan.FLD_ZONE.value_counts().to_dict())
print('zone area km2 by mapped class in Lancaster')
for z in ['A','AE','X']:
 u=unary_union(lan.loc[lan.FLD_ZONE==z,'geometry'].tolist())
 print(z,area_km2(u))
print('all LAN mapped flood polygons union km2',area_km2(all_lan),'SFHA A/AE union km2',area_km2(sfha))
# per tract overlap and summaries; geodesic tract and overlay areas
out=[]
for _,r in tr.iterrows():
 inter=r.geometry.intersection(sfha)
 a=area_km2(inter); ta=area_km2(r.geometry)
 out.append((r.GEOID, int(r.P1_001N), a,ta, a/ta if ta else 0, not inter.is_empty))
print('tract total',len(out),'tracts with any A/AE overlap',sum(x[-1] for x in out))
print('tracts intersecting at least 1%, 10%',sum(x[4]>=.01 for x in out),sum(x[4]>=.1 for x in out))
print('sum tract area',sum(x[3] for x in out),'SFHA area inside tract union',sum(x[2] for x in out),'sum population',sum(x[1] for x in out))
# proportional population allocation is explicitly only a uniform-within-tract screening proxy
print('crude uniform population allocation to A/AE area',sum(x[1]*x[4] for x in out))
print('Top tract overlap ratios')
for x in sorted(out,key=lambda x:x[4],reverse=True)[:10]: print(x[0],round(x[4]*100,2),round(x[2],3),x[1])
# coverage: map subset vs tracts
print('union mapped coverage fraction of tract union',area_km2(all_lan.intersection(unary_union(tr.geometry)))/area_km2(unary_union(tr.geometry)))
