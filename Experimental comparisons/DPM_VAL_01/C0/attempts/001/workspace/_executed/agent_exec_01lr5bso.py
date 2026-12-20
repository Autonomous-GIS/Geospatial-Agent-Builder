import os, json, pandas as pd, geopandas as gpd, numpy as np
from collections import Counter
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; os.makedirs(W,exist_ok=True)
a=pd.read_csv(os.path.join(D,'acs_fl.csv'),dtype={'GEOID':'string','state':'string','county':'string','tract':'string'})
g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
# stable keyed checks
acs_ids=a.GEOID.astype('string'); geo_ids=g.GEOID.astype('string')
acs_dup=acs_ids.duplicated(keep=False); geo_dup=geo_ids.duplicated(keep=False)
join_ids=set(acs_ids.dropna()) & set(geo_ids.dropna())
missing_geo=sorted(set(acs_ids.dropna())-set(geo_ids.dropna())); missing_acs=sorted(set(geo_ids.dropna())-set(acs_ids.dropna()))
# attributes, valid metrics
numcols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
geo_idx=g.set_index('GEOID',drop=False)
acs_idx=a.set_index('GEOID',drop=False)
# Geometry diagnostics and projected overlap test
invalid=int((~g.geometry.is_valid).sum()); null_geom=int(g.geometry.isna().sum()); empty_geom=int(g.geometry.is_empty.sum())
bounds=[float(v) for v in g.total_bounds]
state_mismatch=int((g.STATEFP != g.GEOID.str[:2]).sum())
geo_comp_mismatch=int(((g.STATEFP+g.COUNTYFP+g.TRACTCE) != g.GEOID).sum())
# Candidate pairs and overlap area in Florida Albers (area units m²)
pairs=g.sindex.query(g.geometry,predicate='intersects'); ii,jj=pairs; take=ii<jj; ii=ii[take]; jj=jj[take]
gp=g.to_crs(3086); overlap_count=0; max_overlap=0.0
for i,j in zip(ii,jj):
    ar=float(gp.geometry.iloc[i].intersection(gp.geometry.iloc[j]).area)
    if ar>1.0:
        overlap_count += 1; max_overlap=max(max_overlap,ar)
# ACS identity based on encoded pieces
id_state=int((a.state != acs_ids.str[:2]).sum())
id_county=int((a.county != acs_ids.str[2:5]).sum())
id_tract=int((a.tract != acs_ids.str[5:]).sum())
# Build tract-level rows, retaining ACS attributes and geometry status
records=[]
for _, r in a.iterrows():
    geoid=r.GEOID
    q=geo_idx.loc[geoid] if geoid in geo_idx.index else None
    issues=[]
    if acs_dup.loc[a.index[a.GEOID.eq(geoid)]].any() if (a.GEOID==geoid).any() else False: issues.append('DUPLICATE_ACS_GEOID')
    if geoid in missing_geo: issues.append('NO_MATCHING_TRACT_GEOMETRY')
    if q is not None:
        if geo_dup.loc[g.index[g.GEOID.eq(geoid)]].any(): issues.append('DUPLICATE_GEOMETRY_GEOID')
        if q.STATEFP+q.COUNTYFP+q.TRACTCE != geoid: issues.append('GEOMETRY_GEOID_COMPONENT_MISMATCH')
        if q.STATEFP!='12': issues.append('GEOMETRY_NOT_FLORIDA')
        if not q.geometry.is_valid or q.geometry.is_empty: issues.append('GEOMETRY_INVALID_OR_EMPTY')
        if q.ALAND==0: issues.append('ZERO_LAND_AREA_WATER_TRACT')
    if pd.isna(r.median_household_income_usd_est): issues.append('MISSING_MEDIAN_HOUSEHOLD_INCOME')
    if r.total_population_est==0: issues.append('ZERO_POPULATION')
    if r.poverty_universe_est==0: issues.append('ZERO_POVERTY_UNIVERSE')
    elif r.total_population_est>0 and r.poverty_universe_est/r.total_population_est < .10:
        issues.append('LOW_POVERTY_UNIVERSE_RELATIVE_TO_POPULATION')
    row={
      'GEOID':geoid,'ACS_NAME':r.NAME,'state':r.state,'county':r.county,'tract':r.tract,
      'geometry_countyfp':None if q is None else q.COUNTYFP,
      'geometry_tractce':None if q is None else q.TRACTCE,
      'total_population_est':r.total_population_est,
      'median_household_income_usd_est':r.median_household_income_usd_est,
      'poverty_universe_est':r.poverty_universe_est,'below_poverty_est':r.below_poverty_est,
      'poverty_universe_population_ratio':(float(r.poverty_universe_est/r.total_population_est) if r.total_population_est else np.nan),
      'ALAND_m2':None if q is None else int(q.ALAND), 'AWATER_m2':None if q is None else int(q.AWATER),
      'geometry_valid':None if q is None else bool(q.geometry.is_valid),
      'matched_geometry':q is not None,'issue_count':len(issues),
      'integrity_status':'WARN' if issues else 'PASS','issue_codes':'|'.join(issues) if issues else ''
    }
    records.append(row)
report=pd.DataFrame(records)
# precise counts
income_missing=int(a.median_household_income_usd_est.isna().sum())
zero_pop=int(a.total_population_est.eq(0).sum()); zero_pov=int(a.poverty_universe_est.eq(0).sum())
zero_pov_positive_pop=int((a.poverty_universe_est.eq(0)&a.total_population_est.gt(0)).sum())
low_ratio=int(((a.poverty_universe_est>0)&a.total_population_est.gt(0)&(a.poverty_universe_est/a.total_population_est<.10)).sum())
nonzero_pop_missing_income=int((a.median_household_income_usd_est.isna()&a.total_population_est.gt(0)).sum())
nonint={c:int(((a[c].dropna()%1)!=0).sum()) for c in numcols}
negative={c:int((a[c]<0).sum()) for c in numcols}
poverty_gt_universe=int((a.below_poverty_est>a.poverty_universe_est).sum())
pov_universe_gt_pop=int((a.poverty_universe_est>a.total_population_est).sum())
# exact geometry land + water consistency in projected CRS
area_ratio=gp.geometry.area/(g.ALAND+g.AWATER).replace(0,np.nan)
# write
csv_path=os.path.join(W,'acs_integrity_report.csv'); report.to_csv(csv_path,index=False,na_rep='')
summary={
 'report_status':'PASS_WITH_CAVEATS',
 'recommendation':'The supplied tract geometries and ACS rows are structurally and geographically aligned for a 1:1 tract join. Do not publish as a fully documented demographics release until ACS vintage/period, estimate provenance, and uncertainty metadata are documented; handle unavailable estimates and zero denominators explicitly.',
 'inputs':{
  'acs_file':'acs_fl.csv','tract_file':'tracts_fl.gpkg','tract_layer':'tracts','tract_crs':str(g.crs),
  'acs_rows':int(len(a)),'tract_features':int(len(g)),'acs_distinct_geoid':int(acs_ids.nunique()),'tract_distinct_geoid':int(geo_ids.nunique()),
  'acs_state_codes':sorted(a.state.dropna().unique().tolist()),'geometry_state_codes':sorted(g.STATEFP.dropna().unique().tolist()),
  'county_count_in_acs':int(a.county.nunique()),'county_count_in_tracts':int(g.COUNTYFP.nunique())
 },
 'geographic_match':{
  'matched_geoid_count':len(join_ids),'acs_without_geometry_count':len(missing_geo),'tracts_without_acs_count':len(missing_acs),
  'duplicate_acs_geoid_rows':int(acs_dup.sum()),'duplicate_tract_geoid_rows':int(geo_dup.sum()),
  'acs_state_component_mismatch_rows':id_state,'acs_county_component_mismatch_rows':id_county,'acs_tract_component_mismatch_rows':id_tract,
  'geometry_geoid_component_mismatch_rows':geo_comp_mismatch,'geometry_non_florida_rows':state_mismatch,
  'geometry_invalid_count':invalid,'geometry_null_count':null_geom,'geometry_empty_count':empty_geom,
  'positive_area_overlaps_gt_1m2':overlap_count,'max_overlap_area_m2':max_overlap,
  'geometry_bounds_lonlat':{'min_lon':bounds[0],'min_lat':bounds[1],'max_lon':bounds[2],'max_lat':bounds[3]},
  'projected_geometry_vs_ALAND_plus_AWATER_area_ratio_min':float(area_ratio.min()),
  'projected_geometry_vs_ALAND_plus_AWATER_area_ratio_max':float(area_ratio.max()),
  'tract_features_with_zero_land_area':int(g.ALAND.eq(0).sum())
 },
 'acs_quality':{
  'missing_values_by_field':{c:int(a[c].isna().sum()) for c in numcols},
  'missing_median_income_rows_with_positive_population':nonzero_pop_missing_income,
  'zero_population_rows':zero_pop,'zero_poverty_universe_rows':zero_pov,
  'zero_poverty_universe_with_positive_population_rows':zero_pov_positive_pop,
  'poverty_universe_below_10pct_of_population_rows_when_positive':low_ratio,
  'below_poverty_exceeds_universe_rows':poverty_gt_universe,
  'poverty_universe_exceeds_total_population_rows':pov_universe_gt_pop,
  'negative_value_counts':negative,'noninteger_value_counts':nonint,
  'total_population_range':[float(a.total_population_est.min()),float(a.total_population_est.max())],
  'median_income_range_nonmissing':[float(a.median_household_income_usd_est.min()),float(a.median_household_income_usd_est.max())]
 },
 'tract_report':{'rows':int(len(report)),'warn_rows':int(report.integrity_status.eq('WARN').sum()),'pass_rows':int(report.integrity_status.eq('PASS').sum()),'issue_code_counts':dict(Counter(code for s in report.issue_codes for code in s.split('|') if code))},
 'limitations':['No ACS vintage/period, table identifiers, source URLs, or estimate margins of error are present in the supplied inputs; internal matching cannot establish that ACS and tract vintages are contemporaneous or substantively correct.','No authoritative external Florida tract frame was supplied, so completeness is assessed by one-to-one agreement between the two supplied files, not by independent verification against the Census tract universe.','Missing median household income and zero/small poverty universes require explicit suppression/NA treatment and denominator-aware interpretation before public release.']
}
json_path=os.path.join(W,'audit_summary.json')
with open(json_path,'w') as f: json.dump(summary,f,indent=2,allow_nan=False)
# validate saved outputs
check=pd.read_csv(csv_path); sj=json.load(open(json_path))
print(json.dumps({'csv':csv_path,'csv_rows':len(check),'csv_columns':len(check.columns),'json':json_path,'summary_status':sj['report_status'],'matched':sj['geographic_match']['matched_geoid_count'],'warn_rows':sj['tract_report']['warn_rows'],'issue_counts':sj['tract_report']['issue_code_counts'],'files':{os.path.basename(p):os.path.getsize(p) for p in [csv_path,json_path]}},indent=2))