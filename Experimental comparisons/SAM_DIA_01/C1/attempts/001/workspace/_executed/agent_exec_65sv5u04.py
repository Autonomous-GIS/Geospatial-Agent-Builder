import os, geopandas as gpd, pandas as pd, numpy as np, shapely
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
# Inputs: county boundary and all tract polygons in Centre County, PA (FIPS 42027).
c0=gpd.read_file(D/'counties.geojson'); c0=c0[c0.GEOID.astype(str)=='42027'].to_crs('EPSG:4326')
tr=gpd.read_file(D/'tracts_pa.gpkg',where="COUNTYFP = '027'")
tr=tr[(tr.STATEFP=='42')&(tr.COUNTYFP=='027')].to_crs('EPSG:26918').reset_index(drop=True)
# Limit read by county bbox, then retain road/thoroughfare MTFCC S1* features.
r0=gpd.read_file(D/'roads_pa.gpkg',bbox=tuple(c0.total_bounds))
r0=r0[r0.MTFCC.fillna('').str.startswith('S1')].copy().to_crs('EPSG:26918').reset_index(drop=True)
r0['source_row_id']=np.arange(len(r0))
county=c0.to_crs('EPSG:26918').geometry.union_all()
r0['geometry']=r0.geometry.map(lambda g:g.intersection(county) if g is not None else None)
r=gpd.GeoDataFrame(r0[r0.geometry.map(lambda g:g is not None and not g.is_empty and g.length>1e-8)].copy(),geometry='geometry',crs='EPSG:26918').reset_index(drop=True)
r['length_m']=r.length
# Every positive line/tract intersection contributes to the fractional in-tract method.
idx=tr.sindex; polys=list(tr.geometry); pairs=[]
for i,g in enumerate(r.geometry):
    for j in idx.query(g,predicate='intersects'):
        L=g.intersection(polys[int(j)]).length
        if L>1e-7: pairs.append((i,int(j),float(L)))
p=pd.DataFrame(pairs,columns=['road_i','tract_i','intersection_m'])
byroad=p.groupby('road_i').intersection_m.sum().reindex(range(len(r)),fill_value=0)
matched=np.flatnonzero(byroad.to_numpy()>0)
unmatched=np.flatnonzero(byroad.to_numpy()==0)
# normalize intersections per source road, conserving its county-clipped length and preventing
# coincident shared-tract-border pieces from being counted more than once.
roadlen=r.length.to_numpy()
p['fractional_m']=p.apply(lambda z: z.intersection_m*roadlen[int(z.road_i)]/byroad.iloc[int(z.road_i)],axis=1)
fractional=p.groupby('tract_i').fractional_m.sum().reindex(range(len(tr)),fill_value=0).to_numpy()
# Whole-road approaches assign the whole county-clipped source segment to one tract.
mid_assign=[]; max_assign=[]
for i in matched:
    cand=p[p.road_i==i]
    pt=r.geometry.iloc[i].interpolate(roadlen[i]/2)
    containing=[int(j) for j in idx.query(pt,predicate='intersects')]
    if containing:
        # boundary midpoint: choose tract with greatest overlap, GEOID for deterministic ties
        midj=sorted(containing,key=lambda j:(-float(cand.loc[cand.tract_i==j,'intersection_m'].sum()),str(tr.iloc[j].GEOID)))[0]
    else:
        midj=int(cand.sort_values('intersection_m',ascending=False).iloc[0].tract_i)
    mid_assign.append((midj,roadlen[i]))
    top=cand.intersection_m.max()
    tied=cand[cand.intersection_m>=top-1e-8].copy()
    maxj=int(tied.assign(gid=tied.tract_i.map(lambda j:str(tr.iloc[int(j)].GEOID))).sort_values('gid').iloc[0].tract_i)
    max_assign.append((maxj,roadlen[i]))
def accumulate(assign):
    a=np.zeros(len(tr))
    for j,L in assign:a[j]+=L
    return a
mid=accumulate(mid_assign); maxov=accumulate(max_assign)
# tract output
out=tr[['GEOID','NAMELSAD']].copy().rename(columns={'GEOID':'tract_geoid','NAMELSAD':'tract_name'})
out['road_km_fractional_clipped']=fractional/1000
out['road_km_midpoint_assignment']=mid/1000
out['road_km_max_overlap_assignment']=maxov/1000
out['midpoint_minus_fractional_km']=(mid-fractional)/1000
out['max_overlap_minus_fractional_km']=(maxov-fractional)/1000
out['midpoint_change_pct']=(mid/fractional-1)*100
out['max_overlap_change_pct']=(maxov/fractional-1)*100
out=out.sort_values('tract_geoid').reset_index(drop=True)
out.to_csv(W/'tract_road_method_comparison.csv',index=False,float_format='%.4f')
# summaries and validation diagnostics
m1=out.midpoint_minus_fractional_km.abs(); m2=out.max_overlap_minus_fractional_km.abs()
county_km=r.length.sum()/1000; matched_km=roadlen[matched].sum()/1000; excluded_km=roadlen[unmatched].sum()/1000
sumfrac=fractional.sum()/1000; summid=mid.sum()/1000; summax=maxov.sum()/1000
raw_intersection_km=p.intersection_m.sum()/1000
# road overlap coverage checks (length sum across tracts vs source length)
excess_km=np.maximum(byroad.to_numpy()-roadlen,0).sum()/1000
under_positive_km=np.maximum(roadlen-byroad.to_numpy(),0)[matched].sum()/1000
summary=(f"tracts={len(tr)} roads_bbox_S1={len(r0)} county_clipped={len(r)} matched={len(matched)} unmatched={len(unmatched)} "
 f"county_km={county_km:.6f} matched_km={matched_km:.6f} excluded_km={excluded_km:.6f} "
 f"fractional={sumfrac:.6f} midpoint={summid:.6f} maxoverlap={summax:.6f} rawoverlap={raw_intersection_km:.6f} "
 f"boundary_excess={excess_km:.6f} positive_under={under_positive_km:.9f} "
 f"mid_abs_max={m1.max():.6f} mid_abs_median={m1.median():.6f} max_abs_max={m2.max():.6f} max_abs_median={m2.median():.6f} "
 f"mid_gt5pct={(out.midpoint_change_pct.abs()>5).sum()} max_gt5pct={(out.max_overlap_change_pct.abs()>5).sum()} "
 f"invalid={(~r.geometry.is_valid).sum()} empty={r.geometry.is_empty.sum()} null={r.geometry.isna().sum()} linearid_duplicates={r.LINEARID.duplicated().sum()}")
print(summary)
print('MTFCC count',r.MTFCC.value_counts().sort_index().to_dict())
print('largest deltas midpoint')
print(out.assign(abs=out.midpoint_minus_fractional_km.abs()).sort_values('abs',ascending=False)[['tract_geoid','road_km_fractional_clipped','road_km_midpoint_assignment','midpoint_minus_fractional_km','midpoint_change_pct']].head(5).to_string(index=False))
print('largest deltas max-overlap')
print(out.assign(abs=out.max_overlap_minus_fractional_km.abs()).sort_values('abs',ascending=False)[['tract_geoid','road_km_fractional_clipped','road_km_max_overlap_assignment','max_overlap_minus_fractional_km','max_overlap_change_pct']].head(5).to_string(index=False))