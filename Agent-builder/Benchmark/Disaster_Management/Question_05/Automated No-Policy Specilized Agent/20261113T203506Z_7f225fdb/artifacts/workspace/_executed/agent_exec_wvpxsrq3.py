import geopandas as gpd, os
from shapely.ops import unary_union
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'D02_regional.gpkg')); t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')); g=Geod(ellps='WGS84')
def repair(x): return x if x.is_valid else x.buffer(0)
def ar(x): return abs(g.geometry_area_perimeter(x)[0]) if x and not x.is_empty else 0
# organize subtypes and zones, repaired geometries
for fld,vals in [('FLD_ZONE',['A','AE','X']),('ZONE_SUBTY',['0.2 PCT ANNUAL CHANCE FLOOD HAZARD','AREA OF MINIMAL FLOOD HAZARD','FLOODWAY'])]:
 groups={v:unary_union([repair(x) for x in a.loc[a[fld]==v,'geometry']]) for v in vals}
 print('\n',fld)
 for v,geom in groups.items():
  area=sum(ar(repair(r.geometry).intersection(geom)) for _,r in t.iterrows())/1e6
  n=sum(not repair(r.geometry).intersection(geom).is_empty and ar(repair(r.geometry).intersection(geom))>1 for _,r in t.iterrows())
  print(v,round(area,2),'sqkm, tracts',n)
# overlap A vs AE
u={v:unary_union([repair(x) for x in a.loc[a.FLD_ZONE==v,'geometry']]) for v in ['A','AE','X']}
print('A-AE overlap inside tracts km2',round(sum(ar(repair(r.geometry).intersection(u['A']).intersection(u['AE'])) for _,r in t.iterrows())/1e6,6))
print('combined unique A/AE area',round(sum(ar(repair(r.geometry).intersection(unary_union([u['A'],u['AE']]))) for _,r in t.iterrows())/1e6,3))
print('tracts any AAE',sum(ar(repair(r.geometry).intersection(unary_union([u['A'],u['AE']])))>100 for _,r in t.iterrows()))
