import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, json
from shapely.ops import unary_union
from pyproj import Geod
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); work=pathlib.Path(os.environ['AGENT_WORKSPACE']); crs='EPSG:26918'
roads_ll=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); roads_ll=roads_ll[roads_ll.county_geoid.eq('42027')].copy().reset_index(drop=True)
tract_ll=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); tract_ll=tract_ll[tract_ll.GEOID.str.startswith('42027')].copy().sort_values('GEOID').reset_index(drop=True)
county_ll=gpd.read_file(root/'counties.geojson'); county_ll=county_ll[county_ll.GEOID.astype(str)=='42027'].copy()
assert len(county_ll)==1
r0=roads_ll.to_crs(crs); t=tract_ll.to_crs(crs); c=county_ll.to_crs(crs).geometry.iloc[0]
r0['road_idx']=np.arange(len(r0)); r0['source_len_m']=r0.length
# Outer county clipping defines the in-county input linework; keep source feature IDs and calculate remaining geometry length.
r0['geometry']=r0.geometry.map(lambda g:g.intersection(c))
r=r0.loc[(~r0.geometry.is_empty) & (r0.geometry.length>1e-8)].copy().reset_index(drop=True)
r['county_len_m']=r.geometry.length
# tract intersections
ov=gpd.overlay(r[['road_idx','county_len_m','geometry']],t[['GEOID','geometry']],how='intersection',keep_geom_type=True)
ov['raw_m']=ov.geometry.length
ov=ov[ov.raw_m>1e-8].copy()
# unique clipped portions; duplicate shared-boundary line segments assigned to lowest GEOID, once per source feature
clip={}; dup={}
for rid,grp in ov.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
    prior=None
    for _,row in grp.iterrows():
        geom=row.geometry
        unq=geom if prior is None else geom.difference(prior)
        clip[row.GEOID]=clip.get(row.GEOID,0)+unq.length
        dup[row.GEOID]=dup.get(row.GEOID,0)+(geom.length-unq.length)
        prior=geom if prior is None else unary_union([prior,geom])
raw=ov.groupby('GEOID').raw_m.sum(); intcnt=ov.groupby('GEOID').road_idx.nunique()
# Midpoint in county-clipped geometry, assign full remaining feature length to one tract.
mid=r[['road_idx','geometry']].copy(); mid.geometry=mid.geometry.interpolate(0.5,normalized=True)
mj=gpd.sjoin(mid,t[['GEOID','geometry']],how='left',predicate='within')
if mj.GEOID.isna().any():
    missing=mj.loc[mj.GEOID.isna(),['road_idx','geometry']]
    fb=gpd.sjoin(missing,t[['GEOID','geometry']],how='left',predicate='intersects')
    fbd=fb.groupby('road_idx').GEOID.agg(lambda x: sorted(x.dropna())[0] if x.notna().any() else None)
    mj.loc[mj.GEOID.isna(),'GEOID']=mj.loc[mj.GEOID.isna(),'road_idx'].map(fbd)
mid_assign=mj.dropna(subset=['GEOID']).sort_values(['road_idx','GEOID']).drop_duplicates('road_idx')
midlen=r[['road_idx','county_len_m']].merge(mid_assign[['road_idx','GEOID']],on='road_idx').groupby('GEOID').county_len_m.sum(); midcount=mid_assign.groupby('GEOID').road_idx.nunique()
# Majority overlap: assign entire county-clipped feature to tract with largest positive intersection, tie GEOID ascending.
parts=ov.groupby(['road_idx','GEOID'],as_index=False).raw_m.sum()
maj=parts.sort_values(['road_idx','raw_m','GEOID'],ascending=[True,False,True]).drop_duplicates('road_idx')
majlen=maj.merge(r[['road_idx','county_len_m']],on='road_idx').groupby('GEOID').county_len_m.sum(); majcnt=maj.groupby('GEOID').road_idx.nunique()
# Deliberately naive comparator: copy the entire county-clipped feature length to every tract with positive-length intersection.
allpairs=ov[['road_idx','GEOID']].drop_duplicates().merge(r[['road_idx','county_len_m']],on='road_idx')
alllen=allpairs.groupby('GEOID').county_len_m.sum(); allcnt=allpairs.groupby('GEOID').road_idx.nunique()
# A separate support sensitivity: intersect roads with tracts without first trimming to county geometry; avoid conflating it with assignment.
rfull=r0[['road_idx','geometry']].copy(); fullov=gpd.overlay(rfull,t[['GEOID','geometry']],how='intersection',keep_geom_type=True); fullov['m']=fullov.length
fullov=fullov[fullov.m>1e-8]
fullclip={}
for rid,grp in fullov.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
    prior=None
    for _,row in grp.iterrows():
        geom=row.geometry; u=geom if prior is None else geom.difference(prior)
        fullclip[row.GEOID]=fullclip.get(row.GEOID,0)+u.length
# output
out=tract_ll[['GEOID','NAMELSAD','NAME']].copy()
out['roads_unique_clipped_km']=out.GEOID.map(clip).fillna(0)/1000
out['roads_midpoint_full_feature_km']=out.GEOID.map(midlen).fillna(0)/1000
out['roads_largest_overlap_full_feature_km']=out.GEOID.map(majlen).fillna(0)/1000
out['roads_full_length_per_intersected_tract_km']=out.GEOID.map(alllen).fillna(0)/1000
out['roads_raw_intersection_km']=out.GEOID.map(raw).fillna(0)/1000
out['shared_boundary_duplicate_removed_km']=out.GEOID.map(dup).fillna(0)/1000
out['roads_tract_polygons_only_no_county_clip_km']=out.GEOID.map(fullclip).fillna(0)/1000
out['county_clip_removed_from_tract_support_km']=out.roads_tract_polygons_only_no_county_clip_km-out.roads_unique_clipped_km
out['input_features_intersecting']=out.GEOID.map(intcnt).fillna(0).astype(int)
out['input_features_midpoint_assigned']=out.GEOID.map(midcount).fillna(0).astype(int)
out['input_features_largest_overlap_assigned']=out.GEOID.map(majcnt).fillna(0).astype(int)
out['input_features_copied_to_tract']=out.GEOID.map(allcnt).fillna(0).astype(int)
for method in ['roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km']:
 out['delta_'+method.replace('roads_','').replace('_km','')+'_vs_unique_clipped_km']=out[method]-out.roads_unique_clipped_km
out.to_csv(work/'tract_road_method_comparison.csv',index=False,float_format='%.6f')
# independent length checks on uncropped selected features; projected CRS vs ellipsoid
geod=Geod(ellps='WGS84'); geod_total=roads_ll.geometry.map(geod.geometry_length).sum()
planar_input=r0.source_len_m.sum(); county_total=r.county_len_m.sum()
# representative sample with ~300 m and long feature, compare projected feature lengths to geodesic original lengths
origproj=roads_ll.to_crs(crs); inp=origproj.length
ix=[int((inp-300).abs().idxmin()),int(inp.idxmax())]
samples=[]
for i in ix:
 samples.append({'LINEARID':str(roads_ll.LINEARID.iloc[i]),'projected_m':float(inp.iloc[i]),'geodesic_m':float(geod.geometry_length(roads_ll.geometry.iloc[i])),'pct_diff':float((inp.iloc[i]/geod.geometry_length(roads_ll.geometry.iloc[i])-1)*100)})
summary={x:float(out[x].sum()) for x in ['roads_unique_clipped_km','roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km','roads_raw_intersection_km','shared_boundary_duplicate_removed_km','roads_tract_polygons_only_no_county_clip_km','county_clip_removed_from_tract_support_km']}
print(json.dumps({'tracts':len(out),'source_selected':len(roads_ll),'county_positive_feature_count':len(r),'source_total_km':planar_input/1000,'county_clipped_total_km':county_total/1000,'county_removed_km':(planar_input-county_total)/1000,'tract_overlay_pairs':len(ov),'n_multi_tract_roads':int((parts.groupby('road_idx').GEOID.nunique()>1).sum()),'n_no_intersection':int(len(r)-ov.road_idx.nunique()),'totals_km':summary,'county_clipped_feature_len_reconcile_km':float(r.county_len_m.sum()/1000),'county_clipped_vs_clip_total_diff_m':float(county_total-out.roads_unique_clipped_km.sum()*1000),'uncropped_tract_clip_reconcile_km':float(sum(fullclip.values())/1000),'geodesic_total_original_km':float(geod_total/1000),'planar_original_km':float(planar_input/1000),'planar_vs_geod_pct':float((planar_input/geod_total-1)*100),'samples':samples,'geojson_tract_counties_area_diff_sqkm':None},indent=2))
