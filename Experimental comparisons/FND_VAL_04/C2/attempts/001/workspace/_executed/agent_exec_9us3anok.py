import geopandas as gpd, os, numpy as np, json
from pathlib import Path
from shapely.geometry import LineString, MultiLineString, GeometryCollection
from shapely.ops import unary_union
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
# rederive key geometries for diagnosis
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID=='53033'].to_crs('EPSG:32610').geometry.iloc[0]
t=gpd.read_file(root/'tracts_wa.gpkg',where="STATEFP='53' AND COUNTYFP='033'").to_crs('EPSG:32610')
r=gpd.read_file(root/'roads_wa.gpkg',where=None,bbox=(-122.70,46.95,-120.90,47.90)).to_crs('EPSG:32610')
tg=[x.intersection(c) for x in t.geometry]
u=unary_union(tg)
def lparts(g):
 if g is None or g.is_empty:return []
 if isinstance(g,LineString):return [g]
 if isinstance(g,MultiLineString):return list(g.geoms)
 if isinstance(g,GeometryCollection):return sum([lparts(x) for x in g.geoms],[])
 return []
# lengths for 10 top records and whole population in each mask
L_union=L_cty=L_trsum=0; diff_types={}; duplicate_source_subset=[]
for i,g in enumerate(r.geometry.array):
 if g is None or g.is_empty:continue
 cu=g.intersection(c); uu=g.intersection(u)
 lc=sum(x.length for x in lparts(cu)); lu=sum(x.length for x in lparts(uu))
 L_cty+=lc; L_union+=lu
 # compute overlapping tract individual clip lengths only for candidates
 total=0
 for p in tg:
  if g.intersects(p): total+=sum(x.length for x in lparts(g.intersection(p)))
 L_trsum+=total
 if total-lu>0.01: duplicate_source_subset.append((i, total-lu, total,lu))
print(json.dumps({'county_km':L_cty/1000,'tract_union_km':L_union/1000,'tract_intersections_sum_km':L_trsum/1000,'sum_over_union_km':(L_trsum-L_union)/1000,'county_minus_tract_union_km':(L_cty-L_union)/1000,'source_lines_with_tract_overlap':len(duplicate_source_subset),'top_overlap':sorted(duplicate_source_subset,key=lambda a:a[1],reverse=True)[:10]},indent=2))
print('tract areas', sorted([(t.iloc[i].GEOID,t.iloc[i].NAMELSAD,tg[i].area/1e6,tg[i].length/1000) for i in range(len(t))],key=lambda x:x[2],reverse=True)[:4])
