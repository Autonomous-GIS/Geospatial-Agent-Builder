import os,json,time
import numpy as np,pandas as pd,geopandas as gpd,shapely
from shapely.geometry import shape
from pyproj import Geod,Transformer
p=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']
roads=gpd.read_file(p+'/roads_wa.gpkg'); tracts=gpd.read_file(p+'/tracts_wa.gpkg')
f=next(x for x in json.load(open(p+'/counties.geojson'))['features'] if x['properties'].get('GEOID')=='53033'); county=gpd.GeoSeries([shape(f['geometry'])],crs=4326).to_crs(32610).iloc[0]
king=roads[roads.county_geoid.eq('53033')].copy().to_crs(32610).reset_index(drop=True); kt=tracts[tracts.GEOID.astype(str).str.startswith('53033')].copy().to_crs(32610).sort_values('GEOID').reset_index(drop=True)
clips=shapely.intersection(king.geometry.array,county); lens=shapely.length(clips); positive=lens>0
unique=shapely.union_all(clips[positive]); unique_len=float(shapely.length(unique)); comps=np.asarray(unique.geoms,dtype=object) if hasattr(unique,'geoms') else np.array([unique],dtype=object)
tgeom=kt.geometry.to_numpy(); tree=shapely.STRtree(tgeom)
sp=tree.query(clips[positive],predicate='intersects'); si=shapely.intersection(clips[positive][sp[0]],tgeom[sp[1]]); sl=shapely.length(si)
src_by=np.bincount(sp[1],weights=sl,minlength=len(kt)); src_count=np.bincount(sp[1][sl>0],minlength=len(kt)); src_sum=float(sl.sum())
pairs=tree.query(comps,predicate='intersects'); inter=shapely.intersection(comps[pairs[0]],tgeom[pairs[1]]); il=shapely.length(inter)
raw_by=np.bincount(pairs[1],weights=il,minlength=len(kt)); raw_sum=float(il.sum()); line_len=shapely.length(comps); lraw=np.bincount(pairs[0],weights=il,minlength=len(comps)); diff=lraw-line_len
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
trans=Transformer.from_crs(32610,4326,always_xy=True)
def inv(x):
 a,b=trans.transform(x[:,0],x[:,1]); return np.column_stack((a,b))
geod=Geod(ellps='WGS84'); geod_unique=float(geod.geometry_length(shapely.transform(unique,inv)))
clip_ll=shapely.transform(clips[positive],inv); geod_features=float(sum(geod.geometry_length(g) for g in clip_ll))
# Exact duplicate nonzero clipped geometries, ignoring empty records
wkb=[g.wkb for g in clips[positive]]; dupdf=pd.DataFrame({'wkb':wkb,'length':lens[positive]}).groupby('wkb').agg(records=('length','size'),one_length=('length','first')); dupdf=dupdf[dupdf.records>1]
exact_dup_extra_km=float(((dupdf.records-1)*dupdf.one_length).sum()/1000)
accounts=pd.DataFrame({'GEOID':kt.GEOID.astype(str),'tract_name':kt.NAMELSAD,'source_feature_count_intersecting':src_count.astype(int),'source_feature_intersection_km':src_by/1000,'unique_linework_raw_overlay_km':raw_by/1000,'boundary_deduplicated_km':alloc/1000})
accounts['boundary_and_gap_adjustment_km']=accounts.boundary_deduplicated_km-accounts.unique_linework_raw_overlay_km
accounts['boundary_deduplicated_miles']=accounts.boundary_deduplicated_km/1.609344
accounts.to_csv(os.path.join(w,'tract_road_accounts.csv'),index=False,float_format='%.6f')
source_unclipped=float(shapely.length(king.geometry.array).sum()/1000); source_clipped=float(lens.sum()/1000); recommended=unique_len/1000; mi=1.609344
values=[
 ('countywide','county_tagged_records_unclipped_planar',source_unclipped,'Diagnostic only: sum of 66,653 King-tagged source records before clipping; includes outside-county portions and records with no in-county length.'),
 ('countywide','county_clipped_source_feature_sum_planar',source_clipped,'Sum each source feature after clipping to county polygon; coincident/duplicate source records retained.'),
 ('countywide','county_clipped_source_feature_sum_geodesic',geod_features/1000,'Independent WGS84 ellipsoidal length check on the same clipped source records; duplicates retained.'),
 ('countywide','county_clipped_unique_linework_union_planar_RECOMMENDED',recommended,'Projected length of topological union of all county-clipped road linework; coincident duplicate line portions counted once.'),
 ('countywide','county_clipped_unique_linework_union_geodesic',geod_unique/1000,'Independent WGS84 ellipsoidal length check on the projected unique linework.'),
 ('tract aggregate','sum_source_feature_intersections_raw',src_sum/1000,'Sum of record-by-tract intersections. Counts duplicate source records and counts shared tract-boundary portions in both adjacent tracts.'),
 ('tract aggregate','sum_unique_linework_intersections_raw',raw_sum/1000,'Unioned linework intersected with tracts before resolving shared-boundary duplication.'),
 ('tract aggregate','sum_unique_linework_allocated_RECOMMENDED',float(alloc.sum())/1000,'Tract-level unique linework after shared-boundary tie-break (lowest GEOID); sub-centimeter overlay residuals assigned to nearest tract.'),
]
rec=[]
for level,method,val,note in values:
 rec.append({'estimate_level':level,'method':method,'length_km':val,'length_miles':val/mi,'difference_from_recommended_km':val-recommended,'difference_from_recommended_pct':(val/recommended-1)*100,'record_count_or_note':note})
pd.DataFrame(rec).to_csv(os.path.join(w,'length_reconciliation.csv'),index=False,float_format='%.6f')
print('features',len(king),'positive',int(positive.sum()),'tracts',len(kt))
print('unclipped',source_unclipped,'clip_feature',source_clipped,'union',recommended,'geod union',geod_unique/1000,'geod feat',geod_features/1000)
print('source raw tract',src_sum/1000,'union raw',raw_sum/1000,'allocated',alloc.sum()/1000,'exact duplicate extra',exact_dup_extra_km,'groups',len(dupdf))
print('components',len(comps),'excess components',len(oi),'gap components',len(ui),'largest line gap',max(0,-diff.min()),'tracts',len(accounts),'zero feature tracts',sum(src_count==0))
print('output allocated sum km',accounts.boundary_deduplicated_km.sum(),'diff m',accounts.boundary_deduplicated_km.sum()*1000-unique_len)
print('accounts top',accounts.nlargest(3,'boundary_deduplicated_km')[['GEOID','boundary_deduplicated_km']].to_dict('records'))
