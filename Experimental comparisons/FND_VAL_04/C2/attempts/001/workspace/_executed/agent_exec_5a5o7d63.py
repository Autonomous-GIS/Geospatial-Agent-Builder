import os, json, time
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import LineString, MultiLineString, GeometryCollection
from shapely.ops import unary_union
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
crs='EPSG:32610'
c=gpd.read_file(root/'counties.geojson'); c=c[c.GEOID.astype(str)=='53033'].to_crs(crs); cg=c.geometry.iloc[0]
t=gpd.read_file(root/'tracts_wa.gpkg',where="STATEFP='53' AND COUNTYFP='033'").to_crs(crs)
t['clipgeom']=t.geometry.intersection(cg)
r=gpd.read_file(root/'roads_wa.gpkg',layer='roads',bbox=(-122.70,46.95,-120.90,47.90)).to_crs(crs)
def lines(g):
 if g is None or g.is_empty:return []
 if isinstance(g,LineString):return [g] if g.length>0 else []
 if isinstance(g,MultiLineString):return [q for q in g.geoms if q.length>0]
 if isinstance(g,GeometryCollection):return [q for z in g.geoms for q in lines(z)]
 return []
# Group candidate lines by tract and subtract previously allocated shared boundary portions in stable GEOID order.
si=t.sindex
order=np.argsort(t.GEOID.to_numpy())
assigned_km=np.zeros(len(t),dtype=float); raw_km=np.zeros(len(t),dtype=float)
positive_features=np.zeros(len(t),dtype=int); raw_features=np.zeros(len(t),dtype=int)
road_clip_km=0.0; t0=time.time()
for geom in r.geometry.array:
 if geom is None or geom.is_empty: continue
 county_line=geom.intersection(cg)
 if not lines(county_line): continue
 # Work on lineal clipped pieces only
 county_line=unary_union(lines(county_line))
 inds=np.asarray(si.query(county_line,predicate='intersects'),dtype=int)
 if len(inds)==0: continue
 inds=sorted(inds,key=lambda i:t.GEOID.iloc[i])
 previously=None
 for j in inds:
  tg=t.clipgeom.iloc[j]
  inter=county_line.intersection(tg)
  parts=lines(inter)
  if not parts: continue
  raw=sum(x.length for x in parts)
  raw_km[j]+=raw/1000; raw_features[j]+=1
  line_inter=unary_union(parts)
  unique=line_inter if previously is None else line_inter.difference(previously)
  uparts=lines(unique)
  ul=sum(x.length for x in uparts)
  if ul>0:
   assigned_km[j]+=ul/1000; positive_features[j]+=1
  # record all intersection linework as claimed, so later tracts don't duplicate it
  previously=line_inter if previously is None else unary_union([previously,line_inter])
# account csv
acc=pd.DataFrame({'GEOID':t.GEOID.astype(str),'NAMELSAD':t.NAMELSAD.astype(str),
 'road_length_km':assigned_km,'raw_tract_intersection_km':raw_km,
 'boundary_overlap_removed_km':raw_km-assigned_km,
 'assigned_positive_feature_count':positive_features,'raw_positive_feature_count':raw_features})
acc=acc.sort_values('GEOID').reset_index(drop=True)
acc.to_csv(ws/'tract_road_accounts.csv',index=False,float_format='%.9f')
# Per county-tagged and spatial records group measures; compare sources.
tag=gpd.read_file(root/'roads_wa.gpkg',where="county_geoid='53033'").to_crs(crs)
sp_m=r
# calculate clip totals by geoid and relevant record IDs
counts={}; km={}; nfeat={}
for idx,geom in enumerate(sp_m.geometry.array):
 if geom is None or geom.is_empty: continue
 x=geom.intersection(cg); ll=sum(q.length for q in lines(x))/1000
 if ll<=0: continue
 geoid=str(sp_m.county_geoid.iloc[idx]) if pd.notna(sp_m.county_geoid.iloc[idx]) else 'NULL'
 km[geoid]=km.get(geoid,0)+ll; counts[geoid]=counts.get(geoid,0)+1
# Totals and coverage based on union
union=unary_union(list(t.clipgeom))
roads_sp_total=sum(sum(q.length for q in lines(g.intersection(cg))) for g in sp_m.geometry.array if g is not None)/1000
tract_union_total=sum(sum(q.length for q in lines(g.intersection(union))) for g in sp_m.geometry.array if g is not None)/1000
tract_raw=float(acc.raw_tract_intersection_km.sum()); tract_excl=float(acc.road_length_km.sum())
print(json.dumps({'time_sec':time.time()-t0,'spatial_clip_km':roads_sp_total,'tract_union_km':tract_union_total,'raw_tract_km':tract_raw,'exclusive_tract_km':tract_excl,'removed_km':float(acc.boundary_overlap_removed_km.sum()),'spatial_geoid_km':km,'spatial_geoid_feature_counts':counts,'tract_count':len(acc),'zero_assigned':int((acc.road_length_km==0).sum()),'largest_assigned':acc.nlargest(8,'road_length_km')[['GEOID','NAMELSAD','road_length_km','raw_tract_intersection_km']].to_dict('records'),'raw_minmax': [float(acc.raw_tract_intersection_km.min()),float(acc.raw_tract_intersection_km.max())]},indent=2)[:10000])
