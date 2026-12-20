import os, pandas as pd, numpy as np
from pathlib import Path
input_path=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
out_path=Path(os.environ['AGENT_WORKSPACE'])/'pm25_key_audit.csv'
df=pd.read_csv(input_path)
# Stable source-row lineage: data row index + 2 accounts for CSV header.
df['_source_csv_line']=np.arange(len(df),dtype='int64')+2
pa=df.loc[df.state_fips.eq(42)].copy()
loc=['state_fips','county_fips','site_num']
locday=loc+['date_local']
locdaypoc=loc+['date_local','poc']
src_key=loc+['poc','date_local','sample_duration']
# Attach counts to each retained source row.
pa['site_day_source_rows']=pa.groupby(locday)['site_num'].transform('size').astype('int64')
pa['site_day_poc_count']=pa.groupby(locday)['poc'].transform('nunique').astype('int64')
pa['location_day_key']=pa.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}|{r.date_local}",axis=1)
pa['monitoring_location_key']=pa.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}",axis=1)
pa['source_observation_key']=pa.apply(lambda r:f"{int(r.state_fips):02d}-{int(r.county_fips):03d}-{int(r.site_num):04d}|POC={int(r.poc)}|{r.date_local}|{r.sample_duration}",axis=1)
pa['location_day_poc_row_count']=pa.groupby(locdaypoc)['poc'].transform('size').astype('int64')
pa['source_key_row_count']=pa.groupby(src_key)['site_num'].transform('size').astype('int64')
# Exact-duplicate detection across source-provided fields, rather than audit fields.
orig_cols=list(df.columns.drop('_source_csv_line'))
# pandas source types and exact represented values
pa['exact_source_row_multiplicity']=pa.groupby(orig_cols,dropna=False)['site_num'].transform('size').astype('int64')
pa['identity_assessment']=np.where(pa.location_day_poc_row_count.gt(1),
  'Same location+day+POC has multiple durations; separate source summaries/products; not confirmed duplicate',
  'Unique location+day+POC in this file; retain')
pa['disposition']='Retain; no destructive deduplication'
pa['source_row_number']=pa['_source_csv_line'].astype('int64')
# Arrange lineage and audit first, source columns follow
out_cols=['source_row_number','monitoring_location_key','location_day_key','source_observation_key',
          'source_key_row_count','location_day_poc_row_count','site_day_source_rows','site_day_poc_count',
          'exact_source_row_multiplicity','identity_assessment','disposition'] + [c for c in df.columns if c!='_source_csv_line']
pa[out_cols].to_csv(out_path,index=False)
# validate
chk=pd.read_csv(out_path)
print('output',out_path,'bytes',out_path.stat().st_size,'rows/cols',chk.shape)
print('PA source rows',len(pa),'unique source keys',pa.source_observation_key.nunique(),'exact dup source records',int((pa.exact_source_row_multiplicity>1).sum()))
print('locations',pa.monitoring_location_key.nunique(),'location-days',pa.location_day_key.nunique(),'date range',pa.date_local.min(),pa.date_local.max())
print('location-day POC repeated rows',int((pa.location_day_poc_row_count>1).sum()),'groups',pa.groupby(locdaypoc).ngroups - int((pa.groupby(locdaypoc).size()==1).sum()))
print('sample durations',pa.sample_duration.value_counts().to_dict())
print('day groups by record multiplicity',pa.groupby(locday).size().value_counts().sort_index().to_dict())
print('assessment counts',pa.identity_assessment.value_counts().to_dict())
print('key uniqueness after reread',chk.source_observation_key.nunique()==len(chk), 'lineage uniqueness',chk.source_row_number.nunique()==len(chk))