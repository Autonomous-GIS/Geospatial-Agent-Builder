import os,json,time
import numpy as np,pandas as pd,geopandas as gpd,shapely
from shapely.geometry import shape
from pyproj import Geod,Transformer
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']; t0=time.time()
roads=gpd.read_file(p+'/roads_wa.gpkg'); tracts=gpd.read_file(p+'/tracts_wa.gpkg')
f=next(x for x in json.load(open(p+'/counties.geojson'))['features'] if x['properties'].get('GEOID')=='53033'); county=gpd.GeoSeries([shape(f['geometry'])],crs=4326).to_crs(32610).iloc[0]
king=roads[roads.county_geoid.eq('53033')].copy().to_crs(32610).reset_index(drop=True)
kt=tracts[tracts.GEOID.astype(str).str.startswith('53033')].copy().to_crs(32610).sort_values('GEOID').reset_index(drop=True)
clips=shapely.intersection(king.geometry.array,county); lens=shapely.length(clips); positive=lens>0
unique=shapely.union_all(clips[positive]); unique_len=float(shapely.length(unique)); comps=np.asarray(unique.geoms,dtype=object) if hasattr(unique,'geoms') else np.array([unique],dtype=object)
tgeom=kt.geometry.to_numpy(); tree=shapely.STRtree(tgeom)
# feature/tract overlay
sp=tree.query(clips[positive],predicate='intersects'); si=shapely.intersection(clips[positive][sp[0]],tgeom[sp[1]]); sl=shapely.length(si)
src_by=np.bincount(sp[1],weights=sl,minlength=len(kt)); src_count=np.bincount(sp[1][sl>0],minlength=len(kt)); src_sum=float(sl.sum())
# union linework overlay
pairs=tree.query(comps,predicate='intersects'); inter=shapely.intersection(comps[pairs[0]],tgeom[pairs[1]]); il=shapely.length(inter)
raw_by=np.bincount(pairs[1],weights=il,minlength=len(kt)); raw_sum=float(il.sum())
line_len=shapely.length(comps); lraw=np.bincount(pairs[0],weights=il,minlength=len(comps)); diff=lraw-line_len
# duplicate boundary lines are counted in multiple tract intersections; assign to lowest GEOID. Gaps to nearest tract.
alloc=raw_by.copy(); oi=np.flatnonzero(diff>1e-5); ui=np.flatnonzero(diff < -1e-5)
order=np.lexsort((pairs[1],pairs[0])); pc=pairs[0][order]; pt=pairs[1][order]; gg=inter[order]; ll=il[order]
starts=np.r_[0,np.flatnonzero(np.diff(pc))+1]; ends=np.r_[starts[1:],len(pc)]; groups={int(pc[s]):(s,e) for s,e in zip(starts,ends)}
for ci in oi:
 s,e=groups[int(ci)]; claimed=shapely.GeometryCollection(); new=[]
 for pos in range(s,e):
  part=shapely.difference(gg[pos],claimed); new.append(float(shapely.length(part))); claimed=shapely.union(claimed,gg[pos])
 for pos,nv in zip(range(s,e),new): alloc[pt[pos]]-=ll[pos]-nv
for ci in ui:
 s,e=groups[int(ci)]; rem=shapely.difference(comps[ci],shapely.union_all(gg[s:e])); rm=float(shapely.length(rem))
 if rm>1e-5: alloc[int(np.argmin(shapely.distance(tgeom,rem)))]+=rm
# geodesic check after UTM inverse transform
trans=Transformer.from_crs(32610,4326,always_xy=True)
def inv(x):
 a,b=trans.transform(x[:,0],x[:,1]); return np.column_stack((a,b))
geod=Geod(ellps='WGS84'); unique_ll=shapely.transform(unique,inv); geod_unique=float(geod.geometry_length(unique_ll))
clip_ll=shapely.transform(clips[positive],inv); geod_features=float(sum(geod.geometry_length(g) for g in clip_ll))
# exact duplicated clipped geometry diagnostics, ignore empty/zero-length
wkb=pd.Series([g.wkb for g in clips[positive]])
length_positive=lens[positive]
dup_map=pd.DataFrame({'wkb':wkb,'len':length_positive}).groupby('wkb').agg(records=('len','size'),one_length=('len','first'))
dup_map=dup_map[dup_map.records>1]
exact_dup_extra_km=float(((dup_map.records-1)*dup_map.one_length).sum()/1000)
# accounts
accounts=pd.DataFrame({'GEOID':kt.GEOID.astype(str),'tract_name':kt.NAMELSAD,'source_feature_count_intersecting':src_count.astype(int),'source_feature_intersection_km':src_by/1000,'unique_linework_raw_overlay_km':raw_by/1000,'boundary_deduplicated_km':alloc/1000})
accounts['boundary_and_gap_adjustment_km']=accounts.boundary_deduplicated_km-accounts.unique_linework_raw_overlay_km
accounts['boundary_deduplicated_miles']=accounts.boundary_deduplicated_km/1.609344
accounts.to_csv(os.path.join(w,'tract_road_accounts.csv'),index=False,float_format='%.6f')
# reconciliation entries
mi=1.609344; county_tag_count=len(king); pos_count=int(positive.sum())
values=[
 ('countywide','county-tagged_records_unclipped_planar',float(shapely.length(king.geometry.array))/1000,'Diagnostic only: sum of 66,653 King-tagged source records before clipping; includes outside-county portions and records with no in-county length.'),
 ('countywide','county-clipped_source_feature_sum_planar',float(lens.sum())/1000,'Sum each source feature after clipping to county polygon; duplicate/coincident source records retained.'),
 ('countywide','county-clipped_source_feature_sum_geodesic',geod_features/1000,'Independent WGS84 ellipsoidal length check on the same clipped source records; duplicates retained.'),
 ('countywide','county-clipped_unique_linework_union_planar_RECOMMENDED',unique_len/1000,'Projected length of topological union of all county-clipped road linework; coincident duplicate line portions counted once.'),
 ('countywide','county-clipped_unique_linework_union_geodesic',geod_unique/1000,'Independent WGS84 ellipsoidal length check on the projected unique linework.'),
 ('tract aggregate','sum_source_feature_intersections_raw',src_sum/1000,'Sum of record-by-tract intersections. Counts duplicate source records and counts road portions on shared tract boundaries in each adjacent tract.'),
 ('tract aggregate','sum_unique_linework_intersections_raw',raw_sum/1000,'Sum of unioned linework intersected with tracts before resolving shared-boundary duplication.'),
 ('tract aggregate','sum_unique_linework_allocated_RECOMMENDED',float(alloc.sum())/1000,'Tract-level unique linework lengths after shared-boundary tie-break (lowest GEOID); tiny residual gaps assigned to nearest tract.'),
]
rec=[]
recommended=unique_len/1000
for level,method,val,note in values:
 rec.append({'estimate_level':level,'method':method,'length_km':val,'length_miles':val/mi,'difference_from_recommended_km':val-recommended,'difference_from_recommended_pct':(val/recommended-1)*100 if recommended else None,'record_count_or_note':note})
recon=pd.DataFrame(rec); recon.to_csv(os.path.join(w,'length_reconciliation.csv'),index=False,float_format='%.6f')
# summary diagnostics
sum_alloc=float(alloc.sum()); gap_m=float(np.sum(np.maximum(-diff,0)))
print('features',county_tag_count,'positive',pos_count,'tracts',len(kt),'source clips km',lens.sum()/1000,'unique km',unique_len/1000)
print('source raw tract km',src_sum/1000,'unique raw tract km',raw_sum/1000,'allocated km',sum_alloc/1000,'union geodesic km',geod_unique/1000,'feature geodesic km',geod_features/1000)
print('exact duplicate extra km',exact_dup_extra_km,'duplicate geom groups',len(dup_map),'positive components',len(comps),'overdup components',len(oi),'undergap comps',len(ui),'largest gap m',float(max(-diff.min(),0)),'tract rows',len(accounts),'zero-source tract count',int((src_count==0).sum()))
print('sum output km',accounts.boundary_deduplicated_km.sum(),'allocated-total delta m', (accounts.boundary_deduplicated_km.sum()*1000-unique_len))
print('high tract',accounts.nlargest(3,'boundary_deduplicated_km')[['GEOID','boundary_deduplicated_km']].to_dict('records'))
print('files',os.listdir(w))
