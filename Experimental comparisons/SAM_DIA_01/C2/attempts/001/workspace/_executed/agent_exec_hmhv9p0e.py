import geopandas as gpd, pandas as pd, numpy as np, pathlib, os, json, time, shapely, pyproj
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); work=pathlib.Path(os.environ['AGENT_WORKSPACE']); work.mkdir(exist_ok=True)
roads=gpd.read_file(root/'roads_pa.gpkg',layer='roads')
roads=roads.loc[roads['county_geoid'].eq('42027')].copy().reset_index(drop=True)
tracts=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
tracts=tracts.loc[tracts.GEOID.str.startswith('42027')].copy().reset_index(drop=True)
# local projected metre CRS, Centre County lies within UTM zone 18N
crs='EPSG:26918'
r=roads.to_crs(crs); t=tracts.to_crs(crs)
r['source_len_m']=r.geometry.length
# Overlay retains road index as _roadid; keep only relevant attrs, using source row integer stable id
r['road_idx']=np.arange(len(r))
over=gpd.overlay(r[['road_idx','source_len_m','geometry']], t[['GEOID','geometry']], how='intersection', keep_geom_type=True)
over['clip_m']=over.geometry.length
# remove point-only/zero length overlay records for length-based measures
ovlen=over.loc[over.clip_m>1e-8].copy()
byclip=ovlen.groupby('GEOID').clip_m.sum()
byint=ovlen.groupby('GEOID').road_idx.nunique()
# lengths by road/tract for majority allocation; assign largest intersection length (tie GEOID lexicographic)
maxpart=(ovlen.sort_values(['road_idx','clip_m','GEOID'],ascending=[True,False,True]).drop_duplicates('road_idx'))
# Midpoint in line-distance, assign within polygon; spatial join then deterministic minimum GEOID for ties
mid=r[['road_idx','geometry']].copy(); mid.geometry=mid.geometry.interpolate(0.5,normalized=True)
mj=gpd.sjoin(mid,t[['GEOID','geometry']],how='left',predicate='within')
# fallback boundary/missing cases via intersects; choose smallest GEOID if multiple
missing=mj.GEOID.isna()
if missing.any():
    mids=mid.loc[missing].copy()
    fallback=gpd.sjoin(mids,t[['GEOID','geometry']],how='left',predicate='intersects')
    fb=fallback.groupby('road_idx').GEOID.agg(lambda x: sorted(x.dropna())[0] if x.notna().any() else None)
    mj.loc[missing,'GEOID']=mj.loc[missing,'road_idx'].map(fb)
# for within boundary duplicates (unlikely), ensure exactly one assigned
mid_assign=(mj.dropna(subset=['GEOID']).sort_values(['road_idx','GEOID']).drop_duplicates('road_idx'))
mid_by= r[['road_idx','source_len_m']].merge(mid_assign[['road_idx','GEOID']],on='road_idx').groupby('GEOID').source_len_m.sum()
mid_count=mid_assign.groupby('GEOID').road_idx.nunique()
maj_by=maxpart.groupby('GEOID').source_len_m.sum()
maj_count=maxpart.groupby('GEOID').road_idx.nunique()
intersect_full=ovlen[['road_idx','GEOID']].drop_duplicates().merge(r[['road_idx','source_len_m']],on='road_idx').groupby('GEOID').source_len_m.sum()
# output with all tracts
out=tracts[['GEOID','NAMELSAD','NAME']].copy().sort_values('GEOID').reset_index(drop=True)
out['roads_clipped_km']=out.GEOID.map(byclip).fillna(0)/1000
out['roads_midpoint_assigned_km']=out.GEOID.map(mid_by).fillna(0)/1000
out['roads_largest_overlap_assigned_km']=out.GEOID.map(maj_by).fillna(0)/1000
out['roads_full_length_to_each_intersected_tract_km']=out.GEOID.map(intersect_full).fillna(0)/1000
out['intersecting_road_features']=out.GEOID.map(byint).fillna(0).astype(int)
out['midpoint_assigned_road_features']=out.GEOID.map(mid_count).fillna(0).astype(int)
out['largest_overlap_assigned_road_features']=out.GEOID.map(maj_count).fillna(0).astype(int)
out['delta_midpoint_vs_clipped_km']=out.roads_midpoint_assigned_km-out.roads_clipped_km
out['delta_largest_overlap_vs_clipped_km']=out.roads_largest_overlap_assigned_km-out.roads_clipped_km
out['delta_intersect_full_vs_clipped_km']=out.roads_full_length_to_each_intersected_tract_km-out.roads_clipped_km
out.to_csv(work/'tract_road_method_comparison.csv',index=False,float_format='%.6f')
# Stats reconciliation
summary={col:float(out[col].sum()) for col in ['roads_clipped_km','roads_midpoint_assigned_km','roads_largest_overlap_assigned_km','roads_full_length_to_each_intersected_tract_km']}
print('n roads/tr',len(r),len(t),'overlay rows',len(over),'positive line intersections',len(ovlen),'zero-only overlay',len(over)-len(ovlen))
print('totals km',summary,'source roads sum km',float(r.source_len_m.sum()/1000))
print('sum clipped vs source',float(ovlen.clip_m.sum()/1000),float(r.source_len_m.sum()/1000))
print('road features with intersections',ovlen.road_idx.nunique(),'unmatched',len(r)-ovlen.road_idx.nunique(),'multiple tracts',int((ovlen.groupby('road_idx').GEOID.nunique()>1).sum()))
print('midpoint assigned',mid_assign.road_idx.nunique(),'missing',len(r)-mid_assign.road_idx.nunique(),'multi matches raw',int((mj.groupby('road_idx').GEOID.nunique()>1).sum()))
print('max part roads',maxpart.road_idx.nunique(),'source line km diff majority',float(maj_by.sum()/1000-r.source_len_m.sum()/1000))
print('full intersect total ratio',summary['roads_full_length_to_each_intersected_tract_km']/summary['roads_clipped_km'])
print('bounds projected roads',r.total_bounds,'tracts',t.total_bounds)
print('csv',work/'tract_road_method_comparison.csv', 'size', (work/'tract_road_method_comparison.csv').stat().st_size)
print(out[['GEOID','roads_clipped_km','roads_midpoint_assigned_km','roads_largest_overlap_assigned_km','roads_full_length_to_each_intersected_tract_km']].sort_values('roads_clipped_km',ascending=False).head(5).to_string(index=False))
