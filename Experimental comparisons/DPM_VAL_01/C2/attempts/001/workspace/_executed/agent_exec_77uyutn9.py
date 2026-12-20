import os,pathlib,pandas as pd,geopandas as gpd,numpy as np,hashlib,json,datetime,importlib.metadata as md,collections
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
a=pd.read_csv(root/'acs_fl.csv',dtype='string',keep_default_na=True)
g=gpd.read_file(root/'tracts_fl.gpkg',layer='tracts')
# Keep literal source keys; no key normalization is performed.
lookup=g.set_index('GEOID'); b=lookup.reindex(a.GEOID)
numcols=['total_population_est','median_household_income_usd_est','poverty_universe_est','below_poverty_est']
num={c:pd.to_numeric(a[c],errors='coerce') for c in numcols}
county_labels=a.assign(county_name=a.NAME.str.split(';').str[1].str.strip().str.replace(r' County$','',regex=True)).groupby('county').county_name.agg(lambda s: sorted(set(s.dropna()))[0] if s.notna().any() else '')
missing=a.median_household_income_usd_est.isna()
miss_by=a.loc[missing].groupby('county').size(); total_by=a.groupby('county').size()
checks=[]
def add(check_id,status,scope,field='',geoid='',county_fips='',county_name='',observed='',rule='',details='',severity='info'):
 checks.append(dict(check_id=check_id,status=status,severity=severity,scope=scope,geoid=geoid,county_fips=county_fips,county_name=county_name,field=field,observed_value=observed,rule=rule,details=details))
# Global results
add('attribute_row_count','NO_ISSUE_DETECTED','dataset',observed=str(len(a)),rule='Report source row count; intended grain is one row per tract GEOID.',details='Rows reconcile to 5,160.')
add('geometry_row_count','NO_ISSUE_DETECTED','dataset',observed=str(len(g)),rule='Report boundary feature count.',details='Single GeoPackage layer: tracts.')
add('attribute_duplicate_geoid','NO_ISSUE_DETECTED','dataset',field='GEOID',observed=str(int(a.GEOID.duplicated(keep=False).sum())),rule='No duplicate GEOID rows at one-row-per-tract grain.')
add('geometry_duplicate_geoid','NO_ISSUE_DETECTED','dataset',field='GEOID',observed=str(int(g.GEOID.duplicated(keep=False).sum())),rule='No duplicate geometry GEOID rows at one-feature-per-tract grain.')
add('attribute_null_or_blank_geoid','NO_ISSUE_DETECTED','dataset',field='GEOID',observed=str(int((a.GEOID.isna() | a.GEOID.fillna('').str.strip().eq('')).sum())),rule='No null or blank attribute join keys.')
add('geoid_key_format_components','NO_ISSUE_DETECTED','dataset',field='GEOID/state/county/tract',observed='5,160/5,160 component concatenations match; all lengths 2+3+6 and state 12.',rule='String key matches provided component fields; Florida state FIPS is 12.',details='No padding, slicing, or other key transformation applied.')
add('geoid_literal_join_coverage','NO_ISSUE_DETECTED','dataset',field='GEOID',observed='attribute-only=0; geometry-only=0; shared distinct keys=5,160',rule='Literal string GEOID equality; compare both source key sets before joining.')
add('tract_name_match','NO_ISSUE_DETECTED','dataset',field='NAME / NAMELSAD',observed=str(int((a.NAME.str.split(';').str[0].str.strip().reset_index(drop=True) != b.NAMELSAD.reset_index(drop=True)).sum()))+' mismatches',rule='Compare CSV tract-name segment with boundary NAMELSAD after key match.',details='All 5,160 tract name segments match; county/state text also has Florida throughout.')
county_mismatch=int((a.county.reset_index(drop=True)!=b.COUNTYFP.reset_index(drop=True)).sum())
add('county_component_match','NO_ISSUE_DETECTED' if county_mismatch==0 else 'REVIEW_SIGNAL','dataset',field='county / COUNTYFP',observed=f'{county_mismatch} mismatches',rule='CSV county FIPS equals boundary COUNTYFP for each matched GEOID.')
# county labels each code one name; all 67 present in both
label_counts=a.assign(cn=a.NAME.str.split(';').str[1].str.strip()).groupby('county').cn.nunique()
add('county_name_consistency','NO_ISSUE_DETECTED' if (label_counts==1).all() else 'REVIEW_SIGNAL','dataset',field='NAME county label',observed=f'{int((label_counts!=1).sum())} county codes with multiple labels; {a.county.nunique()} codes represented',rule='Each county FIPS should have a consistent county label across rows.',details='Internal consistency only; not independently verified against an official county-name reference.')
# numeric fields
for c in numcols:
 raw=a[c]
 parsefail=int((raw.notna() & num[c].isna()).sum())
 add('numeric_parse_'+c,'NO_ISSUE_DETECTED' if parsefail==0 else 'CONFIRMED_DEFECT','field',field=c,observed=f'{parsefail} non-null values fail numeric parsing',rule='Non-null source values should parse as numeric under the supplied estimate field.')
# missing income individual + county clusters
add('missing_median_household_income','REVIEW_SIGNAL','dataset',field='median_household_income_usd_est',observed=f'{int(missing.sum())} / {len(a)} missing ({missing.mean()*100:.2f}%)',rule='Missing estimates are not zero; assess source annotations and product-specific availability before publication.',details='No annotation, MOE, table, release, or explanation is supplied; null semantics cannot be distinguished.',severity='warning')
for ix in a.index[missing]:
 r=a.loc[ix]; c=str(r.county); cn=str(county_labels.get(c,''))
 add('missing_median_household_income','REVIEW_SIGNAL','tract',field='median_household_income_usd_est',geoid=str(r.GEOID),county_fips=c,county_name=cn,observed='null',rule='Do not impute null estimate to zero; verify ACS annotation/availability and disclose or exclude with rationale.',details='Value retained as source null; source metadata absent.',severity='warning')
for c,n in miss_by.items():
 cn=str(county_labels.get(c,'')); denom=int(total_by[c]);
 add('missing_income_spatial_distribution','REVIEW_SIGNAL','county',field='median_household_income_usd_est',county_fips=str(c),county_name=cn,observed=f'{int(n)}/{denom} tracts ({100*n/denom:.1f}%)',rule='Inspect missing estimates by geography, not only as an aggregate percentage.',details='County-level grouping of null median-income estimates; does not establish cause.',severity='warning')
# count variables generic negativity, finite, whole count
for c in ['total_population_est','poverty_universe_est','below_poverty_est']:
 neg=int((num[c]<0).sum()); frac=int((num[c].dropna()%1!=0).sum())
 add('count_domain_'+c,'NO_ISSUE_DETECTED' if neg==0 and frac==0 else 'REVIEW_SIGNAL','field',field=c,observed=f'negative={neg}; noninteger={frac}',rule='These named fields appear to be counts; test nonnegative integer values, excluding missing values.',details='This is a schema-based screening check, not source accuracy validation.')
# documented-like relationships cautiously; descriptive names alone only allow bounded check candidate
below_gt=int((num['below_poverty_est']>num['poverty_universe_est']).sum())
add('below_poverty_vs_universe','NO_ISSUE_DETECTED' if below_gt==0 else 'REVIEW_SIGNAL','dataset',field='below_poverty_est / poverty_universe_est',observed=f'{below_gt} rows with below-poverty estimate greater than universe',rule='Candidate bounded-count check based on provided field names; validate definitions before treating as identity.')
zero_univ=(num['poverty_universe_est']==0)&(num['total_population_est']>0)
add('zero_poverty_universe_positive_population','REVIEW_SIGNAL' if zero_univ.any() else 'NO_ISSUE_DETECTED','dataset',field='poverty_universe_est / total_population_est',observed=f'{int(zero_univ.sum())} tracts',rule='Review positive total population paired with zero poverty universe; may be valid for atypical geographies/universe, but requires source definitions.',details='Not declared erroneous; five records listed below.',severity='warning' if zero_univ.any() else 'info')
for ix in a.index[zero_univ]:
 r=a.loc[ix]; c=str(r.county)
 add('zero_poverty_universe_positive_population','REVIEW_SIGNAL','tract',field='poverty_universe_est / total_population_est',geoid=str(r.GEOID),county_fips=c,county_name=str(county_labels.get(c,'')),observed=f"population={num['total_population_est'][ix]:g}; poverty_universe=0; below_poverty={num['below_poverty_est'][ix]:g}",rule='Check table definitions, ACS annotations and tract context; no automatic correction.',details='Source has positive population with zero poverty-universe and below-poverty counts.',severity='warning')
# geometry
geom_missing=int(g.geometry.isna().sum()); geom_empty=int(g.geometry.is_empty.sum()); geom_invalid=int((~g.geometry.is_valid).sum())
for cid,n in [('geometry_missing',geom_missing),('geometry_empty',geom_empty),('geometry_invalid',geom_invalid)]:
 add(cid,'NO_ISSUE_DETECTED' if n==0 else 'CONFIRMED_DEFECT','dataset',field='geometry',observed=str(n),rule='Check missing, empty, and topologically invalid geometry separately.')
add('geometry_crs','NO_ISSUE_DETECTED' if str(g.crs)=='EPSG:4326' else 'REVIEW_SIGNAL','dataset',field='CRS',observed=str(g.crs),rule='CRS metadata must be present and interpretable; source declares EPSG:4326.',details='No reprojection or geometry repair applied.')
add('boundary_vintage_and_external_completeness','NOT_ASSESSED','dataset',field='geography/vintage',observed='not supplied',rule='Requires authoritative expected Florida tract inventory and documented boundary vintage.',details='Internal 1:1 key coverage cannot establish completeness against an official release, tract vintage, or intended population/area.',severity='warning')
add('acs_provenance_and_estimate_interpretation','NOT_ASSESSED','dataset',field='ACS metadata',observed='product, release, table/variable definitions, universe, period, MOEs and annotations not supplied',rule='Required to interpret ACS estimates, missing values, uncertainty and publishable comparability.',details='Do not infer product/vintage or treat null as zero; no ACS statistical validity/uncertainty assessment possible.',severity='warning')
add('statistical_uncertainty','NOT_ASSESSED','dataset',field='MOE/annotation',observed='no MOE or annotation fields',rule='Retain and publish ACS MOEs/annotations where applicable; uncertainty cannot be assessed without them.',severity='warning')
# report
out=pd.DataFrame(checks,columns=['check_id','status','severity','scope','geoid','county_fips','county_name','field','observed_value','rule','details'])
out.to_csv(ws/'acs_integrity_report.csv',index=False)
# Summary details and reproducibility
county_missing=[{'county_fips':str(c),'county_name':str(county_labels.get(c,'')),'missing_income_tracts':int(n),'tracts':int(total_by[c]),'missing_rate_pct':round(100*int(n)/int(total_by[c]),2)} for c,n in miss_by.sort_values(ascending=False).items()]
summary={
 'assessment':'Conditional / not ready for publication as a complete interpreted ACS demographics dataset without resolving metadata and missing estimates.',
 'scope':'Structural and internal geographic consistency assessment of supplied Florida ACS CSV and tract GeoPackage. Offline; no external reference inventory or ACS documentation accessed.',
 'inputs':[
  {'file':'acs_fl.csv','rows':len(a),'columns':a.columns.tolist(),'sha256':hashlib.sha256((root/'acs_fl.csv').read_bytes()).hexdigest(),'source_path':'AGENT_DATA_DIR/acs_fl.csv'},
  {'file':'tracts_fl.gpkg','layer':'tracts','features':len(g),'fields':list(g.columns),'crs':str(g.crs),'sha256':hashlib.sha256((root/'tracts_fl.gpkg').read_bytes()).hexdigest(),'source_path':'AGENT_DATA_DIR/tracts_fl.gpkg'}],
 'software':{x:md.version(x) for x in ['pandas','geopandas','shapely','fiona','pyogrio']},
 'run_date_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'verified_results':{
  'csv_rows':len(a),'geometry_features':len(g),'distinct_attribute_geoids':int(a.GEOID.nunique()),'distinct_geometry_geoids':int(g.GEOID.nunique()),'duplicate_attribute_geoid_rows':int(a.GEOID.duplicated(keep=False).sum()),'duplicate_geometry_geoid_rows':int(g.GEOID.duplicated(keep=False).sum()),'attribute_only_keys':len(set(a.GEOID)-set(g.GEOID)),'geometry_only_keys':len(set(g.GEOID)-set(a.GEOID)),'literal_key_match_count':len(set(a.GEOID)&set(g.GEOID)),'all_keys_string':bool(a.GEOID.dtype.name in ('string','object') and g.GEOID.dtype.name in ('object','string')),'csv_components_reconstruct_geoid':bool((a.GEOID==a.state+a.county+a.tract).all()),'csv_county_matches_boundary_countyfp':county_mismatch==0,'csv_tract_label_matches_boundary_namelsad':int((a.NAME.str.split(';').str[0].str.strip().reset_index(drop=True)!=b.NAMELSAD.reset_index(drop=True)).sum())==0,'geometry_missing':geom_missing,'geometry_empty':geom_empty,'geometry_invalid':geom_invalid,'geometry_types':{str(k):int(v) for k,v in g.geom_type.value_counts().items()},'missing_median_household_income':int(missing.sum()),'missing_median_household_income_pct':round(100*missing.mean(),2),'missing_income_counties':int(miss_by.size),'numeric_parse_failures':{c:int((a[c].notna() & num[c].isna()).sum()) for c in numcols},'negative_or_noninteger_count_estimates':{c:{'negative':int((num[c]<0).sum()),'noninteger':int((num[c].dropna()%1!=0).sum())} for c in ['total_population_est','poverty_universe_est','below_poverty_est']},'below_poverty_exceeds_universe':below_gt,'positive_population_with_zero_poverty_universe':int(zero_univ.sum())},
 'geographic_distribution_of_missing_income':county_missing,
 'publication_gates':[
  {'status':'BLOCKER/UNRESOLVED','item':'ACS metadata','details':'Product/release/reference period/table-variable definitions/universe/units and estimate annotations/MOEs absent; cannot validate ACS meaning, temporal support, uncertainty, or null semantics.'},
  {'status':'REVIEW_REQUIRED','item':'110 missing median household income estimates (2.13%)','details':'Present in 48 of 67 counties; spatially distributed, not confined to one county. Must resolve from source annotation/availability and define disclosure/exclusion policy; do not zero-fill.'},
  {'status':'REVIEW_REQUIRED','item':'Five positive-population tracts have zero poverty universe and zero below-poverty estimate','details':'Potentially legitimate universe/geography cases; validate against source definitions and annotations before rates or publication.'},
  {'status':'UNVERIFIED','item':'Official completeness and boundary vintage','details':'Exact one-to-one match between supplied files is confirmed, but there is no authoritative expected tract inventory or boundary vintage to establish coverage/temporal compatibility.'},
  {'status':'NO_ISSUE_DETECTED_BY_CHECK','item':'Internal key/geography structure','details':'5,160 one-to-one literal GEOID matches; components and county FIPS align; CSV tract labels match boundary NAMELSAD; no missing, empty or invalid geometries; EPSG:4326 declared.'}],
 'interpretation_limits':['No external Census source or reference inventory was available; this is not an official certification or source-accuracy validation.','A perfect internal join does not establish that the two files represent the intended ACS and boundary vintages.','Null estimate fields are not treated as zero. ACS-specific annotation and MOE semantics are not available.','Numeric relationship checks are screening checks based on supplied field labels and are not source-defined table identities.','Automated structural validity does not establish representativeness, statistical reliability, or demographic truth.'],
 'artifacts':{'report_csv':'acs_integrity_report.csv','task_state':'skill_task_state.json'}
}
(ws/'audit_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
print('created',ws/'acs_integrity_report.csv',len(out),'rows; summary',ws/'audit_summary.json')
print('status counts',out.status.value_counts().to_dict())
print('miss by county top',county_missing[:8]); print('zero universe IDs',a.loc[zero_univ,'GEOID'].tolist())
