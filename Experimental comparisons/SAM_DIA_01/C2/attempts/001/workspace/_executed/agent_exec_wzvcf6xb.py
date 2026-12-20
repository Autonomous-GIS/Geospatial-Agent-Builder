import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, json
from shapely.ops import unary_union
from pyproj import Geod, CRS
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); work=pathlib.Path(os.environ['AGENT_WORKSPACE']); crs='EPSG:32128'
roads_ll=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); roads_ll=roads_ll[roads_ll.county_geoid.eq('42027')].copy().reset_index(drop=True)
tract_ll=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); tract_ll=tract_ll[tract_ll.GEOID.str.startswith('42027')].copy().sort_values('GEOID').reset_index(drop=True)
county_df=gpd.read_file(root/'counties.geojson'); county_ll=county_df[county_df.GEOID.astype(str)=='42027'].copy(); assert len(county_ll)==1
rall=roads_ll.to_crs(crs).copy(); rall['road_idx']=np.arange(len(rall)); rall['orig_len_m']=rall.length
tr=tract_ll.to_crs(crs); county_geom=county_ll.to_crs(crs).geometry.iloc[0]
rc=rall[['road_idx','geometry']].copy(); rc['geometry']=rc.geometry.map(lambda g:g.intersection(county_geom)); rc=rc.loc[(~rc.geometry.is_empty)&(rc.geometry.length>1e-8)].copy().reset_index(drop=True); rc['measure_len_m']=rc.length
ovc=gpd.overlay(rc[['road_idx','measure_len_m','geometry']],tr[['GEOID','geometry']],how='intersection',keep_geom_type=True); ovc['raw_m']=ovc.length; ovc=ovc[ovc.raw_m>1e-8].copy()
def unique_by_tract(ov):
    alloc={}; dup={}
    for rid,grp in ov.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
        prior=None
        for _,row in grp.iterrows():
            geom=row.geometry; uq=geom if prior is None else geom.difference(prior)
            alloc[row.GEOID]=alloc.get(row.GEOID,0)+uq.length
            dup[row.GEOID]=dup.get(row.GEOID,0)+(geom.length-uq.length)
            prior=geom if prior is None else unary_union([prior,geom])
    return alloc,dup
clip,dups=unique_by_tract(ovc); raw=ovc.groupby('GEOID').raw_m.sum(); intcnt=ovc.groupby('GEOID').road_idx.nunique()
mid=rc[['road_idx','geometry']].copy(); mid.geometry=mid.geometry.interpolate(0.5,normalized=True)
mj=gpd.sjoin(mid,tr[['GEOID','geometry']],how='left',predicate='within')
if mj.GEOID.isna().any():
 miss=mj.loc[mj.GEOID.isna(),['road_idx','geometry']]; fb=gpd.sjoin(miss,tr[['GEOID','geometry']],how='left',predicate='intersects'); fm=fb.groupby('road_idx').GEOID.agg(lambda x:sorted(x.dropna())[0] if x.notna().any() else None); mj.loc[mj.GEOID.isna(),'GEOID']=mj.loc[mj.GEOID.isna(),'road_idx'].map(fm)
midass=mj.dropna(subset=['GEOID']).sort_values(['road_idx','GEOID']).drop_duplicates('road_idx')
midlen=rc[['road_idx','measure_len_m']].merge(midass[['road_idx','GEOID']],on='road_idx').groupby('GEOID').measure_len_m.sum(); midcount=midass.groupby('GEOID').road_idx.nunique()
parts=ovc.groupby(['road_idx','GEOID'],as_index=False).raw_m.sum(); maj=parts.sort_values(['road_idx','raw_m','GEOID'],ascending=[True,False,True]).drop_duplicates('road_idx'); majlen=maj.merge(rc[['road_idx','measure_len_m']],on='road_idx').groupby('GEOID').measure_len_m.sum(); majcnt=maj.groupby('GEOID').road_idx.nunique()
pairs=ovc[['road_idx','GEOID']].drop_duplicates().merge(rc[['road_idx','measure_len_m']],on='road_idx'); alllen=pairs.groupby('GEOID').measure_len_m.sum(); allcnt=pairs.groupby('GEOID').road_idx.nunique()
ovfull=gpd.overlay(rall[['road_idx','geometry']],tr[['GEOID','geometry']],how='intersection',keep_geom_type=True); ovfull['m']=ovfull.length; ovfull=ovfull[ovfull.m>1e-8]; fullclip,_=unique_by_tract(ovfull)
out=tract_ll[['GEOID','NAMELSAD','NAME']].copy()
out['roads_unique_clipped_km']=out.GEOID.map(clip).fillna(0)/1000
out['roads_midpoint_full_feature_km']=out.GEOID.map(midlen).fillna(0)/1000
out['roads_largest_overlap_full_feature_km']=out.GEOID.map(majlen).fillna(0)/1000
out['roads_full_length_per_intersected_tract_km']=out.GEOID.map(alllen).fillna(0)/1000
out['roads_raw_intersection_km']=out.GEOID.map(raw).fillna(0)/1000
out['shared_boundary_duplicate_removed_km']=out.GEOID.map(dups).fillna(0)/1000
out['roads_tract_only_no_county_clip_km']=out.GEOID.map(fullclip).fillna(0)/1000
out['county_clip_reduction_vs_tract_only_km']=out.roads_tract_only_no_county_clip_km-out.roads_unique_clipped_km
out['input_features_intersecting']=out.GEOID.map(intcnt).fillna(0).astype(int)
out['input_features_midpoint_assigned']=out.GEOID.map(midcount).fillna(0).astype(int)
out['input_features_largest_overlap_assigned']=out.GEOID.map(majcnt).fillna(0).astype(int)
out['input_features_copied_to_tract']=out.GEOID.map(allcnt).fillna(0).astype(int)
for method in ['roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km']:
 out['delta_'+method.replace('roads_','').replace('_km','')+'_vs_unique_clipped_km']=out[method]-out.roads_unique_clipped_km
out=out.sort_values('GEOID').reset_index(drop=True); out.to_csv(work/'tract_road_method_comparison.csv',index=False,float_format='%.6f')
# independent geod on county-cropped linework and input summary
county_total=rc.measure_len_m.sum(); geod=Geod(ellps='WGS84'); rc_ll=rc.to_crs('EPSG:4326'); geod_county=rc_ll.geometry.map(geod.geometry_length).sum()
original=roads_ll.to_crs(crs); planar_source=original.length.sum(); geod_source=roads_ll.geometry.map(geod.geometry_length).sum()
summary={col:float(out[col].sum()) for col in out.columns if col.endswith('_km')}
print(json.dumps({'crs':CRS.from_epsg(32128).name,'counties':len(county_ll),'tracts':len(out),'n_source_features':len(rall),'n_county_clipped_positive':len(rc),'n_zero_county_clipped':len(rall)-len(rc),'county_clipped_total_km':county_total/1000,'county_removed_km':(planar_source-county_total)/1000,'n_overlay_pairs':len(ovc),'roads_multiple_tracts':int((parts.groupby('road_idx').GEOID.nunique()>1).sum()),'no_tract_assigned':len(rc)-ovc.road_idx.nunique(),'county_geodesic_km':geod_county/1000,'county_planar_geodesic_diff_pct':(county_total/geod_county-1)*100,'source_geodesic_km':geod_source/1000,'source_planar_km':planar_source/1000,'source_planar_geodesic_diff_pct':(planar_source/geod_source-1)*100,'totals':summary,'largest':out.loc[out.roads_unique_clipped_km.idxmax(),['GEOID','roads_unique_clipped_km']].to_dict(),'smallest':out.loc[out.roads_unique_clipped_km.idxmin(),['GEOID','roads_unique_clipped_km']].to_dict()},indent=2))