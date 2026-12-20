import os, geopandas as gpd, pandas as pd, numpy as np, shapely, fiona, json
from datetime import datetime
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
source_path=os.path.join(D,'roads_wa.gpkg'); county_path=os.path.join(D,'counties.geojson')
r=gpd.read_file(source_path,layer='roads'); counties=gpd.read_file(county_path)
work_crs='EPSG:26910'
king=counties[counties.GEOID.astype(str)=='53033']
if len(king)!=1: raise ValueError('King County GEOID 53033 must occur exactly once')
poly=king.to_crs(work_crs).geometry.union_all()
rm=r.to_crs(work_crs)
# Spatially select full source lines and clip them to the supplied King County polygon.
idx=np.sort(rm.sindex.query(poly,predicate='intersects'))
cand=rm.iloc[idx].copy()
source_len=cand.geometry.length
clipped=cand.geometry.intersection(poly)
clip_len=clipped.length
line_mask=(~clipped.is_empty)&(clip_len>0)&clipped.geom_type.isin(['LineString','MultiLineString'])
work=cand.loc[line_mask].copy()
work['src_len_m']=source_len.loc[line_mask].astype(float).values
work['length_m']=clip_len.loc[line_mask].astype(float).values
work['was_clipped']=(work.src_len_m-work.length_m>0.01).astype('int8')
work=work.set_geometry(clipped.loc[line_mask]).set_crs(work_crs,allow_override=True)
# Dedupe only exact county-copy replicas: same stable LINEARID and normalized clipped geometry.
# Prefer the record whose source county_geoid matches King; do not collapse similar geometries with distinct IDs.
work['_geom_key']=work.geometry.map(lambda g:g.normalize().wkb_hex if g is not None and not g.is_empty else None)
work['_geoid_priority']=(work.county_geoid.astype(str)!='53033').astype(int)
work=work.sort_values(['_geoid_priority','LINEARID'],kind='stable')
replica_mask=work.duplicated(subset=['LINEARID','_geom_key'],keep='first')
replicas_removed=int(replica_mask.sum())
work=work.loc[~replica_mask].copy()
work=work.drop(columns=['_geom_key','_geoid_priority'])
# Derived review fields; source attributes remain intact.
code_group={'S1100':'primary_road','S1200':'secondary_road','S1400':'local_road','S1500':'vehicular_trail','S1630':'ramp','S1640':'service_drive','S1710':'walkway_pedestrian_trail','S1720':'stairway','S1730':'alley','S1740':'private_service_road','S1750':'private_other_road','S1780':'parking_lot_road','S1820':'bike_path_trail'}
work['coverage_group']=work.MTFCC.map(code_group).fillna('unclassified')
work['source_county_match']=(work.county_geoid.astype(str)=='53033').astype('int8')
work['fullname_missing']=work.FULLNAME.isna().astype('int8')
work['rttyp_missing']=work.RTTYP.isna().astype('int8')
work['linearid_duplicate']=work.LINEARID.duplicated(keep=False).astype('int8')
# Remove helper columns; keep source attributes and explicit QA/measurement fields.
final=work[['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid','coverage_group','length_m','src_len_m','was_clipped','source_county_match','fullname_missing','rttyp_missing','linearid_duplicate','geometry']].copy()
final=final.reset_index(drop=True)
N=len(final)
# Build a structured audit CSV (summary checks + categorical value distributions).
rows=[]
def add(section,metric,field='',value='',count='',denominator='',pct='',assessment='',notes=''):
 rows.append({'section':section,'metric':metric,'field':field,'value':value,'count':count,'denominator':denominator,'percent':pct,'assessment':assessment,'notes':notes})
def pct(n,d): return round(100*n/d,4) if d else ''
add('scope','source_features','', 'all WA source roads',len(r),'','', 'inventory','Source layer roads_wa.gpkg / roads; EPSG:4326.')
add('scope','source_features','county_geoid','King-labeled input',int((r.county_geoid.astype(str)=='53033').sum()),len(r),pct(int((r.county_geoid.astype(str)=='53033').sum()),len(r)),'selection diagnostic','County GEOID 53033 identified against supplied counties.geojson.')
add('scope','spatial_candidates','geometry','lines intersecting King polygon',len(cand),len(r),pct(len(cand),len(r)),'selection','Selection is spatial, then clipped; not solely county_geoid filter.')
add('scope','spatial_candidates','county_geoid','candidate rows tagged 53033',int((cand.county_geoid.astype(str)=='53033').sum()),len(cand),pct(int((cand.county_geoid.astype(str)=='53033').sum()),len(cand)),'attribute consistency','')
add('scope','spatial_candidates','county_geoid','candidate rows tagged other county',int((cand.county_geoid.astype(str)!='53033').sum()),len(cand),pct(int((cand.county_geoid.astype(str)!='53033').sum()),len(cand)),'review flag','These intersect King polygon; source county code is retained and a match flag is supplied.')
source_king_n=int((r.county_geoid.astype(str)=='53033').sum())
king_src_geom=rm.loc[r.county_geoid.astype(str)=='53033'].geometry
king_src_inter=int(king_src_geom.intersects(poly).sum())
add('scope','outside_boundary','county_geoid','King-tagged source rows not intersecting polygon',source_king_n-king_src_inter,source_king_n,pct(source_king_n-king_src_inter,source_king_n),'excluded from spatial inventory','Not included in delivered layer.')
add('scope','clip','geometry','point-only boundary touches excluded',int(((~clipped.is_empty)&(clip_len==0)).sum()),len(cand),'','excluded','Only positive-length linework retained.')
add('scope','deduplication','LINEARID + geometry','exact duplicate county-copy records removed',replicas_removed,len(cand),pct(replicas_removed,len(cand)),'controlled deduplication','Normalized clipped geometry and LINEARID had to match; King county-tagged copy preferred.')
add('scope','output_features','geometry','delivered features',N,'','', 'analysis-ready','Includes all mapped MTFCC classes, including trails, ramps, alleys, private roads, and parking roads.')
add('scope','crs','geometry',work_crs,'','','','measurement CRS','NAD83 / UTM zone 10N; metres.')
# Attribute summaries for original supplied fields plus key derived fields.
for col in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 s=final[col]; null=int(s.isna().sum()); uniq=int(s.nunique(dropna=True))
 assessment='good completeness' if null==0 else ('limited completeness' if pct(null,N)>5 else 'minor missingness')
 if col=='LINEARID': assessment='unique key after exact county-copy deduplication' if null==0 and final.LINEARID.nunique()==N else 'key concern'
 if col=='FULLNAME': assessment='not suitable as required identifier; missing names retained'
 if col=='RTTYP': assessment='sparse route-type field; do not use as coverage inclusion rule'
 if col=='MTFCC': assessment='complete and useful for feature-type stratification; definitions not independently verified'
 if col=='county_geoid': assessment='not a reliable sole spatial filter; some intersecting records have other county tags'
 add('attribute_summary','nulls',col,'',null,N,pct(null,N),assessment,f'unique_nonnull={uniq}')
# Explicit value frequency diagnostics.
for col in ['MTFCC','RTTYP','county_geoid','coverage_group']:
 for val,cnt in final[col].fillna('<NULL>').value_counts(dropna=False).items():
  add('value_counts','frequency',col,str(val),int(cnt),N,pct(int(cnt),N),'descriptive','')
# Key uniqueness / schema / attribute consistency flags.
for metric,field,count,assessment,note in [
 ('duplicate_ids','LINEARID',int(final.LINEARID.duplicated(keep=False).sum()),'pass' if final.LINEARID.is_unique else 'flag','Rows participating in duplicate IDs after replica removal.'),
 ('unknown_mtfcc','MTFCC',int((~final.MTFCC.isin(code_group)).sum()),'pass' if final.MTFCC.isin(code_group).all() else 'review','Against the code mapping used for coverage_group; not an independent source-domain validation.'),
 ('non_WA_state_code','state_code',int((final.state_code!='WA').sum()),'pass' if (final.state_code=='WA').all() else 'review','Expected WA for this input.'),
 ('non_King_county_geoid','county_geoid',int((final.county_geoid.astype(str)!='53033').sum()),'review','Spatially intersecting source records with non-King county tag.'),
 ('fullname_null_and_rttyp_null','FULLNAME / RTTYP',int((final.FULLNAME.isna() & final.RTTYP.isna()).sum()),'descriptive','Co-missing field records.'),
]: add('quality_check',metric,field,'',count,N,pct(count,N),assessment,note)
# Geometry diagnostics and length distribution on clipped output.
add('geometry','null_or_empty','geometry', '',int(final.geometry.isna().sum()+final.geometry.is_empty.sum()),N,pct(int(final.geometry.isna().sum()+final.geometry.is_empty.sum()),N),'pass' if not final.geometry.isna().any() and not final.geometry.is_empty.any() else 'review','')
add('geometry','invalid','geometry','',int((~final.geometry.is_valid).sum()),N,pct(int((~final.geometry.is_valid).sum()),N),'pass' if final.geometry.is_valid.all() else 'review','Line validity does not certify network topology.')
for gt,cnt in final.geom_type.value_counts().items(): add('geometry','type','geometry',gt,int(cnt),N,pct(int(cnt),N),'descriptive','Multipart lines retained.')
for q,val in final.length_m.quantile([0,.01,.05,.5,.95,.99,1]).items(): add('geometry','length_m_quantile','length_m',str(q),float(val),'','', 'descriptive','Clipped length in EPSG:26910 metres.')
add('geometry','clipped_features','was_clipped',1,int(final.was_clipped.sum()),N,pct(int(final.was_clipped.sum()),N),'descriptive','Source portions outside the county polygon were cut off; threshold >0.01 m length loss.')
# Save output layer.
gpkg=os.path.join(W,'king_roads_reviewed.gpkg')
if os.path.exists(gpkg): os.remove(gpkg)
final.to_file(gpkg,layer='king_roads_reviewed',driver='GPKG',index=False)
audit_path=os.path.join(W,'road_attribute_audit.csv')
pd.DataFrame(rows).to_csv(audit_path,index=False)
