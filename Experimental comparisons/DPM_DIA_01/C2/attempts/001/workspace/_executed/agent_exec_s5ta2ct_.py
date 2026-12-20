import os, pathlib, hashlib, json, datetime
import geopandas as gpd, pandas as pd, numpy as np, pyogrio, shapely
from shapely.geometry import GeometryCollection
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); ws.mkdir(parents=True,exist_ok=True)
roads=pyogrio.read_dataframe(root/'roads_wa.gpkg',layer='roads',fid_as_index=True)
roads.index.name='source_fid'
counties=gpd.read_file(root/'counties.geojson')
king4326=counties.loc[counties.GEOID.astype(str)=='53033'].copy()
if len(king4326)!=1: raise ValueError('Expected one King County boundary GEOID 53033')
king=king4326.to_crs('EPSG:32610').geometry.iloc[0]
# population defined by source county_geoid; retain raw source attributes
sel=roads.loc[roads.county_geoid.astype(str)=='53033'].copy()
sel['source_fid']=sel.index.astype('int64')
# projected metric geometry & boundary clip, without altering input
sel=sel.to_crs('EPSG:32610')
intersections=sel.geometry.intersection(king)
lengths=intersections.length
positive=(~intersections.is_empty) & (lengths>0)
# lineal intersection expected; count any geometry-type exceptions
geom_types=intersections.geom_type.value_counts(dropna=False).to_dict()
kept=sel.loc[positive].copy()
kept.geometry=intersections.loc[positive]
# retain only lineal geometry components; assess any unexpected types
badtype=~kept.geom_type.isin(['LineString','MultiLineString'])
if badtype.any(): raise ValueError(f'Unexpected clipped non-line geometry {kept.loc[badtype].geom_type.value_counts().to_dict()}')
# attributes and conservative inventory classification
labels={'S1100':'Primary road','S1200':'Secondary road','S1400':'Local/neighborhood/rural road or city street','S1500':'Vehicular trail','S1630':'Ramp','S1640':'Service drive','S1710':'Walkway/stairway','S1720':'Pedestrian trail/walkway','S1730':'Alley','S1740':'Private road','S1750':'Internal park road','S1780':'Parking-lot road','S1820':'Bicycle path/trail'}
veh={'S1100','S1200','S1400','S1500','S1630','S1640','S1730','S1740','S1750','S1780'}
kept['mtfcc_label']=kept.MTFCC.map(labels).fillna('Unmapped/unknown MTFCC')
kept['vehicle_candidate']=kept.MTFCC.isin(veh)
kept['boundary_clipped']=((sel.geometry.length-intersections.length)>0.01).loc[positive].to_numpy()
kept['clip_length_m']=kept.geometry.length
# Missing and exact geometry duplicate flags on King-coded source rows, before clip
raw_sel=roads.loc[roads.county_geoid.astype(str)=='53033'].copy()
raw_sel['source_fid']=raw_sel.index.astype('int64')
nullname=raw_sel.FULLNAME.isna() | raw_sel.FULLNAME.astype('string').str.strip().eq('').fillna(False)
nullrttyp=raw_sel.RTTYP.isna() | raw_sel.RTTYP.astype('string').str.strip().eq('').fillna(False)
raw_sel['qa_name_missing']=nullname.to_numpy()
raw_sel['qa_rttyp_missing']=nullrttyp.to_numpy()
raw_sel['qa_exact_geom_duplicate']=raw_sel.geometry.map(lambda g:g.wkb).duplicated(keep=False).to_numpy()
flags=raw_sel.set_index('source_fid')[['qa_name_missing','qa_rttyp_missing','qa_exact_geom_duplicate']]
kept=kept.join(flags,on='source_fid')
# source identifiers and diagnostics
nraw=len(raw_sel); nout=len(kept)
nointer=~sel.geometry.intersects(king)
nointer_count=int(nointer.sum()); positive_count=int(positive.sum()); point_touch=int((~positive & ~intersections.is_empty).sum())
partial=(sel.geometry.length-intersections.length)>0.01
# audit csv rows
rows=[]
def add(scope,field,check,value,count,denom,status,examples='',notes=''):
 rate=(count/denom*100) if denom else np.nan
 rows.append(dict(scope=scope,field=field,check=check,value=value,count=int(count) if pd.notna(count) else '',denominator=int(denom) if pd.notna(denom) else '',percent=round(rate,4) if pd.notna(rate) else '',status=status,example_source_fids=examples,notes=notes))
# per source attribute summary + value distributions
for col in ['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid']:
 s=raw_sel[col]
 miss=int((s.isna() | (s.astype('string').str.strip().eq('').fillna(False))).sum())
 add('King County source records',col,'field_summary','null_or_blank',miss,nraw,'observed' if miss else 'no_missing_observed',notes=f'{s.nunique(dropna=True)} distinct non-null values')
 add('King County source records',col,'distinct_values','unique_non_null',int(s.nunique(dropna=True)),nraw,'descriptive')
 for value,count in s.value_counts(dropna=False).items():
  v='[NULL/BLANK]' if pd.isna(value) or (isinstance(value,str) and not value.strip()) else str(value)
  status='observed_value'
  if col=='MTFCC': status='code_domain_plausible_not_independently_validated' if value in labels else 'unmapped_code_review'
  if col=='RTTYP': status='observed_code_not_spec_validated'
  add('King County source records',col,'value_distribution',v,int(count),nraw,status,notes='Frequency of source value; not a correctness test.')
# key logical checks
add('King County source records','LINEARID','uniqueness','duplicate rows',int(raw_sel.LINEARID.duplicated(keep=False).sum()),nraw,'pass' if raw_sel.LINEARID.is_unique else 'review')
add('King County source records','county_geoid','selection consistency','53033',int((raw_sel.county_geoid=='53033').sum()),nraw,'pass')
add('King County source records','state_code','selection consistency','WA',int((raw_sel.state_code=='WA').sum()),nraw,'pass' if (raw_sel.state_code=='WA').all() else 'review')
add('King County source records','FULLNAME','missingness','null or blank',int(nullname.sum()),nraw,'material limitation; field optionality unknown',notes='Substantial unnamed share; does not prove road feature is missing.')
add('King County source records','RTTYP','missingness','null or blank',int(nullrttyp.sum()),nraw,'material limitation; field optionality unknown',notes='Same missing-record pattern as FULLNAME in source; route designation may be inapplicable or unavailable.')
# MTFCC-based missingness profile
for code,grp in raw_sel.groupby('MTFCC',dropna=False):
 add('King County by MTFCC','FULLNAME','null_or_blank_by_class',str(code),int(nullname.loc[grp.index].sum()),len(grp),'descriptive',notes=f'{len(grp)} records in class; see review notes')
 add('King County by MTFCC','RTTYP','null_or_blank_by_class',str(code),int(nullrttyp.loc[grp.index].sum()),len(grp),'descriptive')
# exact geometry duplicated candidates
wkb=raw_sel.geometry.map(lambda g:g.wkb)
dup_mask=wkb.duplicated(keep=False)
add('King County source records','geometry','exact_duplicate_candidate','records in repeated exact-WKB groups',int(dup_mask.sum()),nraw,'review candidates; retain',examples=';'.join(raw_sel.loc[dup_mask,'source_fid'].astype(str).head(12)),notes='Exact same 2D geometry occurs on distinct LINEARIDs/records; may reflect duplicated/repeated representation, must not delete automatically.')
# Geometry, boundary, clip results
add('King County selection / boundary','county_geoid + geometry','no positive-length overlap','source-geoid 53033 but line wholly outside King boundary',nointer_count,nraw,'boundary attribution/extent discrepancy; excluded from clipped deliverable',examples=';'.join(sel.loc[nointer,'source_fid'].astype(str).head(12)),notes='County boundary is supplied GeoJSON, transformed to EPSG:32610; possible vintage or assignment differences; not confirmed errors.')
add('King County selection / boundary','geometry','boundary extension','geoid-selected source lines extend beyond boundary',int(partial.sum()),nraw,'clipped for county-bounded output',notes='Includes wholly outside features; source geometry is preserved only in input, output geometry is intersection with county polygon.')
add('King County selection / boundary','geometry','positive-length clip output','features retained',nout,nraw,'processed')
add('King County selection / boundary','geometry','zero-length/touch-only intersection','features omitted from line output',point_touch,nraw,'not included',notes=f'Intersection geometry types before positive-length filter: {geom_types}')
add('King County selection / boundary','geometry','clipped length','sum length km',round(float(kept.clip_length_m.sum()/1000),3),np.nan,'descriptive',notes='EPSG:32610 planar length after clipping; all source MTFCCs included.')
# assign audit statuses by class distributions and coverage category
for code, label in labels.items():
 grp=raw_sel.loc[raw_sel.MTFCC==code]
 add('King County source records','MTFCC','class coverage',f'{code} | {label}',len(grp),nraw,'preserved; use filter according to inventory scope')
# Write audit
outcsv=ws/'road_attribute_audit.csv'
pd.DataFrame(rows).to_csv(outcsv,index=False)
# output schema; reindex with stable source key as attribute (not index)
keepcols=['source_fid','LINEARID','FULLNAME','RTTYP','MTFCC','mtfcc_label','vehicle_candidate','state_code','county_geoid','boundary_clipped','clip_length_m','qa_name_missing','qa_rttyp_missing','qa_exact_geom_duplicate','geometry']
output=kept[keepcols].copy().reset_index(drop=True)
outgpkg=ws/'king_roads_reviewed.gpkg'
if outgpkg.exists(): outgpkg.unlink()
output.to_file(outgpkg,layer='king_roads_reviewed',driver='GPKG',index=False)
# Reopen and validate artifact
check=gpd.read_file(outgpkg,layer='king_roads_reviewed')
assert len(check)==nout and check.crs.to_epsg()==32610
assert check.LINEARID.notna().all() and check.geometry.notna().all() and (~check.geometry.is_empty).all()
assert check.geom_type.isin(['LineString','MultiLineString']).all()
assert np.isclose(check.geometry.length.sum(),check.clip_length_m.sum(),rtol=1e-8,atol=1e-5)
# reproducibility direct aggregation
assert check.vehicle_candidate.sum()==output.vehicle_candidate.sum()
# sample duplicates and metrics
print(json.dumps({'source_rows':len(roads),'king_geoid_rows':nraw,'positive_clip_rows':nout,'outside_boundary_rows':nointer_count,'touch_only_rows':point_touch,'partially_or_outside':int(partial.sum()),'null_fullname':int(nullname.sum()),'null_rttyp':int(nullrttyp.sum()),'unique_linearid':int(raw_sel.LINEARID.nunique()),'exact_duplicate_geom_records':int(dup_mask.sum()),'vehicle_candidates':int(check.vehicle_candidate.sum()),'nonvehicle_class_records':int((~check.vehicle_candidate).sum()),'clipped_length_km':round(float(check.geometry.length.sum()/1000),3),'crs':str(check.crs),'intersection_geom_types':geom_types,'output_bytes':outgpkg.stat().st_size,'audit_bytes':outcsv.stat().st_size},indent=2))