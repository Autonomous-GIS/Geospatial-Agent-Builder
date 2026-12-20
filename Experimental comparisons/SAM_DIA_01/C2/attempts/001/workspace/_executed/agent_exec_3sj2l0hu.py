import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, json
from shapely.ops import unary_union
from pyproj import Geod, CRS
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); work=pathlib.Path(os.environ['AGENT_WORKSPACE']); crs='EPSG:26918'
roads_ll=gpd.read_file(root/'roads_pa.gpkg',layer='roads')
roads_ll=roads_ll.loc[roads_ll.county_geoid.eq('42027')].copy().reset_index(drop=True)
tracts_ll=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
tracts_ll=tracts_ll.loc[tracts_ll.GEOID.str.startswith('42027')].copy().sort_values('GEOID').reset_index(drop=True)
r=roads_ll.to_crs(crs); r['road_idx']=np.arange(len(r)); r['length_m']=r.length
tr=tracts_ll.to_crs(crs)
over=gpd.overlay(r[['road_idx','length_m','geometry']],tr[['GEOID','geometry']],how='intersection',keep_geom_type=True)
over['raw_clip_m']=over.geometry.length
pos=over.loc[over.raw_clip_m>1e-8].copy()
# Unique portion-in-tract, sequential GEOID overlay priority: duplicate linework exactly on a shared tract boundary goes to lexicographically first GEOID.
clip_by={}; boundary_dup_by={};
for rid, group in pos.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
    prior=None
    for _, row in group.iterrows():
        geom=row.geometry
        raw=geom.length
        uniq=geom if prior is None else geom.difference(prior)
        unique_len=uniq.length
        clip_by[row.GEOID]=clip_by.get(row.GEOID,0)+unique_len
        boundary_dup_by[row.GEOID]=boundary_dup_by.get(row.GEOID,0)+(raw-unique_len)
        prior=geom if prior is None else unary_union([prior,geom])
raw_clip=pos.groupby('GEOID').raw_clip_m.sum()
features_int=pos.groupby('GEOID').road_idx.nunique()
# whole input feature assigned by its halfway point along line, one tract; spatial point within should be unique; use intersects/min GEOID fallback if any
mid=r[['road_idx','geometry']].copy(); mid.geometry=mid.geometry.interpolate(0.5,normalized=True)
mj=gpd.sjoin(mid,tr[['GEOID','geometry']],how='left',predicate='within')
if mj.GEOID.isna().any():
    miss=mj.loc[mj.GEOID.isna(),['road_idx','geometry']]
    fb=gpd.sjoin(miss,tr[['GEOID','geometry']],how='left',predicate='intersects')
    vals=fb.groupby('road_idx').GEOID.agg(lambda x: sorted(x.dropna())[0] if x.notna().any() else None)
    mj.loc[mj.GEOID.isna(),'GEOID']=mj.loc[mj.GEOID.isna(),'road_idx'].map(vals)
mid_assign=mj.dropna(subset=['GEOID']).sort_values(['road_idx','GEOID']).drop_duplicates('road_idx')
midlen=r[['road_idx','length_m']].merge(mid_assign[['road_idx','GEOID']],on='road_idx').groupby('GEOID').length_m.sum()
midcnt=mid_assign.groupby('GEOID').road_idx.nunique()
# Whole road assigned to tract with maximum intersected length; GEOID ascending tie break.
road_part=pos.groupby(['road_idx','GEOID'],as_index=False).raw_clip_m.sum()
majority=(road_part.sort_values(['road_idx','raw_clip_m','GEOID'],ascending=[True,False,True]).drop_duplicates('road_idx'))
majlen=majority.merge(r[['road_idx','length_m']],on='road_idx').groupby('GEOID').length_m.sum()
majcnt=majority.groupby('GEOID').road_idx.nunique()
# Naive many-to-many approach: copy each feature's full length to every tract with positive-length intersection.
allassign=pos[['road_idx','GEOID']].drop_duplicates().merge(r[['road_idx','length_m']],on='road_idx')
alllen=allassign.groupby('GEOID').length_m.sum(); allcnt=allassign.groupby('GEOID').road_idx.nunique()
out=tracts_ll[['GEOID','NAMELSAD','NAME']].copy()
out['roads_unique_clipped_km']=out.GEOID.map(clip_by).fillna(0)/1000
out['roads_midpoint_full_feature_km']=out.GEOID.map(midlen).fillna(0)/1000
out['roads_largest_overlap_full_feature_km']=out.GEOID.map(majlen).fillna(0)/1000
out['roads_full_length_per_intersected_tract_km']=out.GEOID.map(alllen).fillna(0)/1000
out['roads_raw_intersection_km']=out.GEOID.map(raw_clip).fillna(0)/1000
out['shared_boundary_duplicate_removed_km']=out.GEOID.map(boundary_dup_by).fillna(0)/1000
out['input_features_intersecting']=out.GEOID.map(features_int).fillna(0).astype(int)
out['input_features_midpoint_assigned']=out.GEOID.map(midcnt).fillna(0).astype(int)
out['input_features_largest_overlap_assigned']=out.GEOID.map(majcnt).fillna(0).astype(int)
out['input_features_copied_to_tract']=out.GEOID.map(allcnt).fillna(0).astype(int)
for method in ['roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km']:
    out['delta_'+method.replace('roads_','').replace('_km','')+'_vs_unique_clipped_km']=out[method]-out.roads_unique_clipped_km
out=out.sort_values('GEOID').reset_index(drop=True)
out.to_csv(work/'tract_road_method_comparison.csv',index=False,float_format='%.6f')
# Reconciliation / independent geodesic check
geod=Geod(ellps='WGS84')
geod_lens=roads_ll.geometry.map(geod.geometry_length)
total_planar=r.length_m.sum(); total_geod=geod_lens.sum()
# sample shortest, median, longest features
ix=[int(r.length_m.idxmin()),int(np.argsort(r.length_m.to_numpy())[len(r)//2]),int(r.length_m.idxmax())]
checks=[]
for i in ix:
    checks.append({'road_idx':i,'planar_m':float(r.length_m.iloc[i]),'geodesic_m':float(geod_lens.iloc[i]),'pct_diff':float((r.length_m.iloc[i]/geod_lens.iloc[i]-1)*100)})
totals={c:float(out[c].sum()) for c in ['roads_unique_clipped_km','roads_midpoint_full_feature_km','roads_largest_overlap_full_feature_km','roads_full_length_per_intersected_tract_km','roads_raw_intersection_km','shared_boundary_duplicate_removed_km']}
print(json.dumps({'tracts':len(out),'roads':len(r),'totals_km':totals,'feature_count_checks':{'midpoint':int(mid_assign.road_idx.nunique()),'largest_overlap':int(majority.road_idx.nunique()),'positive_intersection':int(pos.road_idx.nunique()),'features_no_tract':int(len(r)-pos.road_idx.nunique()),'multiple_tract_features':int((road_part.groupby('road_idx').GEOID.nunique()>1).sum())},'planar_total_m':float(total_planar),'geodesic_total_m':float(total_geod),'geodesic_vs_planar_pct':float((total_planar/total_geod-1)*100),'samples':checks,'max_tract_row':out.loc[out.roads_unique_clipped_km.idxmax()].to_dict(),'file_bytes':(work/'tract_road_method_comparison.csv').stat().st_size},indent=2))
