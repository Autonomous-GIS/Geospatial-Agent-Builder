import geopandas as gpd, os
from shapely.ops import unary_union
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(D,'D02_regional.gpkg')); t=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')); geod=Geod(ellps='WGS84')
def fix(g): return g if g.is_valid else g.buffer(0)
def ar(g): return abs(geod.geometry_area_perimeter(g)[0]) if not g.is_empty else 0
subtypes=['0.2 PCT ANNUAL CHANCE FLOOD HAZARD','AREA OF MINIMAL FLOOD HAZARD','FLOODWAY']
for fld,vals in [('FLD_ZONE',['A','AE','X']),('ZONE_SUBTY',subtypes)]:
 merged={v:unary_union([fix(x) for x in a.loc[a[fld]==v,'geometry']]) for v in vals}
 valsums={v:0 for v in vals}; counts={v:0 for v in vals}
 for _,r in t.iterrows():
  tg=fix(r.geometry)
  for v,m in merged.items():
   inter=tg.intersection(m); area=ar(inter)
   valsums[v]+=area
   counts[v]+=area>1
 print(fld,{v:(round(valsums[v]/1e6,2),counts[v]) for v in vals})
 if fld=='FLD_ZONE':
  ae_union=unary_union([merged['A'],merged['AE']]);
  sumarea=0; overlap=0; n=0
  for _,r in t.iterrows():
   x=fix(r.geometry).intersection(ae_union); sumarea+=ar(x); n+=ar(x)>100
   overlap+=ar(fix(r.geometry).intersection(merged['A']).intersection(merged['AE']))
  print('combined unique',round(sumarea/1e6,2),'km2; overlap',round(overlap/1e6,5),'km2; tracts',n)
