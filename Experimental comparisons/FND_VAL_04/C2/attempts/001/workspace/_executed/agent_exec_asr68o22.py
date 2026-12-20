import os, json, time
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np, shapely
from shapely.geometry import LineString, MultiLineString, GeometryCollection
from shapely.ops import unary_union
from pyproj import CRS
root=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE']); crs='EPSG:32610'
county=gpd.read_file(root/'counties.geojson'); county=county[county.GEOID.astype(str)=='53033'].to_crs(crs); cg=county.geometry.iloc[0]
tracts=gpd.read_file(root/'tracts_wa.gpkg',where="STATEFP='53' AND COUNTYFP='033'").to_crs(crs)
tracts['clipgeom']=tracts.geometry.intersection(cg)
roads=gpd.read_file(root/'roads_wa.gpkg',layer='roads',bbox=(-122.70,46.95,-120.90,47.90)).to_crs(crs)
def parts(g):
 if g is None or g.is_empty:return []
 if isinstance(g,LineString):return [g] if g.length>0 else []
 if isinstance(g,MultiLineString):return [x for x in g.geoms if x.length>0]
 if isinstance(g,GeometryCollection):return [p for z in g.geoms for p in parts(z)]
 return []
union=unary_union(list(tracts.clipgeom))
idx=tracts.sindex
order_key=tracts.GEOID.astype(str).to_numpy()
raw=np.zeros(len(tracts)); unique=np.zeros(len(tracts)); raw_fc=np.zeros(len(tracts),int); unique_fc=np.zeros(len(tracts),int)
t0=time.time(); road_union_km=0.0
for geom in roads.geometry.array:
 if geom is None or geom.is_empty:continue
 target=geom.intersection(union)
 tparts=parts(target)
 if not tparts:continue
 road_union_km += sum(p.length for p in tparts)/1000
 target=unary_union(tparts)
 inds=np.asarray(idx.query(target,predicate='intersects'),dtype=int)
 if not len(inds):continue
 inds=sorted(inds,key=lambda i:order_key[i])
 claimed=None
 for j in inds:
  isect=target.intersection(tracts.clipgeom.iloc[j]); ip=parts(isect)
  if not ip:continue
  iline=unary_union(ip); ilen=iline.length
  raw[j]+=ilen/1000; raw_fc[j]+=1
  exclusive=iline if claimed is None else iline.difference(claimed)
  ep=parts(exclusive); elen=sum(x.length for x in ep)
  if elen>0:
   unique[j]+=elen/1000; unique_fc[j]+=1
  claimed=iline if claimed is None else unary_union([claimed,iline])
acc=pd.DataFrame({'GEOID':tracts.GEOID.astype(str),'NAMELSAD':tracts.NAMELSAD.astype(str),
 'road_length_km':unique,'raw_tract_intersection_km':raw,
 'boundary_overlap_removed_km':raw-unique,
 'assigned_positive_feature_count':unique_fc,'raw_positive_feature_count':raw_fc})
acc=acc.sort_values('GEOID').reset_index(drop=True)
acc.to_csv(ws/'tract_road_accounts.csv',index=False,float_format='%.9f')
# County metrics: geoid-filtered population and spatial clipped population
# County population spatial/attribute totals; preserve rows without deduplication
county_sp_len=0; sp_n=0; by_geoid={}; by_geoid_n={}
for i,g in enumerate(roads.geometry.array):
 ll=sum(q.length for q in parts(g.intersection(cg))) if g is not None else 0
 if ll>0:
  county_sp_len+=ll/1000; sp_n+=1
  key=str(roads.county_geoid.iloc[i]) if pd.notna(roads.county_geoid.iloc[i]) else 'NULL'
  by_geoid[key]=by_geoid.get(key,0)+ll/1000; by_geoid_n[key]=by_geoid_n.get(key,0)+1
roads_tag=gpd.read_file(root/'roads_wa.gpkg',where="county_geoid='53033'").to_crs(crs)
tag_len=sum(sum(p.length for p in parts(g.intersection(cg))) for g in roads_tag.geometry.array if g is not None)/1000
tag_n=sum(1 for g in roads_tag.geometry.array if g is not None and sum(p.length for p in parts(g.intersection(cg)))>0)
# geodesic check from county clipped spatial linework
geod=CRS.from_epsg(4326).get_geod(); clips=[]
for g in roads.geometry.array:
 if g is not None:
  p=parts(g.intersection(cg))
  if p:clips.extend(p)
clipgeo=gpd.GeoSeries(clips,crs=crs).to_crs('EPSG:4326')
geod_km=sum(abs(geod.geometry_length(g)) for g in clipgeo.array)/1000
# Geometry/population audits
union_m=union
union_length=road_union_km
raw_total=float(acc.raw_tract_intersection_km.sum()); unique_total=float(acc.road_length_km.sum())
# distribution of source classes in spatial clipped county estimate
class_km={}; class_count={}
for cls,g in zip(roads.MTFCC,roads.geometry.array):
 ll=sum(p.length for p in parts(g.intersection(cg))) if g is not None else 0
 if ll>0:
  k=str(cls) if pd.notna(cls) else 'NULL'; class_km[k]=class_km.get(k,0)+ll/1000; class_count[k]=class_count.get(k,0)+1
# count duplicate LINEARID rows in spatial bbox and among county-clipped positive rows
posids=[]
for i,g in enumerate(roads.geometry.array):
 if g is not None and sum(p.length for p in parts(g.intersection(cg)))>0:posids.append(roads.LINEARID.iloc[i])
summary={
 'county_spatial_projected_km':county_sp_len,'county_spatial_projected_positive_features':sp_n,
 'county_geoid_53033_projected_km':tag_len,'county_geoid_53033_positive_features':tag_n,
 'county_spatial_geodesic_km':geod_km,'tract_union_projected_km':union_length,
 'tract_raw_overlay_km':raw_total,'tract_exclusive_km':unique_total,
 'boundary_overlap_removed_km':raw_total-unique_total,
 'county_minus_tract_union_km':county_sp_len-unique_total,
 'county_minus_tract_union_pct':(county_sp_len-unique_total)/county_sp_len*100,
 'tract_count':len(tracts),'zero_length_tract_count':int((acc.road_length_km==0).sum()),
 'tract_union_area_km2':union.area/1e6,'county_area_km2':cg.area/1e6,
 'tract_area_shortfall_km2':(cg.area-union.area)/1e6,
 'source_county_geoid_breakdown_km':by_geoid,'source_county_geoid_feature_counts':by_geoid_n,
 'MTFCC_clipped_length_km':class_km,'MTFCC_clipped_feature_count':class_count,
 'roads_spatial_bbox_rows':len(roads),'roads_spatial_duplicate_LINEARID_rows':int(roads.LINEARID.duplicated().sum()),
 'county_clipped_duplicate_LINEARID_rows':int(pd.Series(posids).duplicated().sum()),
 'county_crs':str(county.crs),'tract_crs':str(tracts.crs),'roads_crs':str(roads.crs),'measure_crs':crs,
 'software':{'geopandas':gpd.__version__,'shapely':shapely.__version__,'pyproj':__import__('pyproj').__version__},
 'top_tracts':acc.nlargest(5,'road_length_km')[['GEOID','NAMELSAD','road_length_km']].to_dict('records'),
 'runtime_exclusive_seconds':time.time()-t0,
 'aggregate_check_abs_diff_km':abs(unique_total-road_union_km)
}
(ws/'analysis_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2)[:12000])