import os, pathlib, pandas as pd, numpy as np, json, hashlib, platform
from datetime import datetime
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); out=pathlib.Path(os.environ['AGENT_WORKSPACE'])
f=root/'pm25_daily.csv'
df=pd.read_csv(f, low_memory=False)
df['_source_row']=np.arange(2,len(df)+2) # CSV line number
# PA+date selection
D=df[(df.state_fips==42)&df.date_local.between('2023-01-01','2024-12-31')].copy()
D['date']=pd.to_datetime(D.date_local,format='%Y-%m-%d',errors='raise')
D['year']=D.date.dt.year
policies={
 'strict_24h_like':['24-HR BLK AVG','24 HOUR'],
 '24hr_block_average_only':['24-HR BLK AVG'],
 '1hr_daily_mean_only':['1 HOUR'],
 '24hour_duration_only':['24 HOUR'],
}
# Generate policy-tagged preserved input records, with explicit policy definition available in md
chunks=[]
for pol,durs in policies.items():
 x=D[D.sample_duration.isin(durs)].copy()
 x.insert(0,'selection_policy',pol)
 x['source_row_number']=x['_source_row']
 chunks.append(x[['selection_policy','source_row_number','state_fips','county_fips','site_num','poc','latitude','longitude','date_local','year','pm25_daily_mean','units','observation_count','sample_duration']])
long=pd.concat(chunks,ignore_index=True)
long.to_csv(out/'pa_pm25_analysis.csv',index=False,float_format='%.6f')

# summarize using explicit site-day aggregation: mean POC records within each duration, then equal-weight duration strata within site-day
summ=[]
site_year_data={}
for pol,durs in policies.items():
 x=D[D.sample_duration.isin(durs)].copy()
 # one source-duration site-day mean, then equal-weight duration-specific means
 bydur=x.groupby(['county_fips','site_num','date','year','sample_duration'],as_index=False).agg(value=('pm25_daily_mean','mean'), raw_rows=('pm25_daily_mean','size'), pocs=('poc','nunique'))
 day=bydur.groupby(['county_fips','site_num','date','year'],as_index=False).agg(site_day_mean=('value','mean'), duration_strata=('sample_duration','nunique'), raw_rows=('raw_rows','sum'), pocs=('pocs','sum'))
 # annual site coverage and means
 sy=day.groupby(['county_fips','site_num','year']).agg(site_mean=('site_day_mean','mean'), n_days=('date','nunique'), n_months=('date',lambda s:s.dt.to_period('M').nunique()), site_days=('site_day_mean','size')).reset_index()
 sy['eligible']= (sy.n_days>=30)&(sy.n_months>=9)
 site_year_data[pol]=(day,sy)
 for yr in [2023,2024]:
  s=sy[(sy.year==yr)&sy.eligible]
  d=day[day.year==yr]
  all_site_ids=set(map(tuple,sy.loc[(sy.year==yr)&sy.eligible,['county_fips','site_num']].values.tolist()))
  sm=s.site_mean.mean() if len(s) else np.nan
  weighted=d.site_day_mean.mean() if len(d) else np.nan
  med=s.site_mean.median() if len(s) else np.nan
  paired=sy[sy.eligible].pivot(index=['county_fips','site_num'],columns='year',values='site_mean').dropna(subset=[2023,2024]) if sy.eligible.any() else pd.DataFrame()
  pairedn=len(paired)
  paired_mean=float(paired[yr].mean()) if pairedn else np.nan
  paired_delta=float((paired[2024]-paired[2023]).mean()) if pairedn else np.nan
  summ.append(dict(selection_policy=pol,year=yr,selected_durations='; '.join(durs),eligible_sites=n if False else len(s),site_days=int(d.site_day_mean.size),raw_source_rows=int(x[x.year==yr].shape[0]),n_sites_any=int(sy[sy.year==yr].shape[0]),eligible_site_days=int(s.loc[:, 'n_days'].sum()) if len(s) else 0,mean_site_day_ug_m3=weighted,mean_of_eligible_site_means_ug_m3=sm,median_eligible_site_mean_ug_m3=med,eligible_site_mean_paired_cohort_ug_m3=paired_mean,common_sites_eligible_both_years=pairedn,paired_cohort_change_2024_minus_2023_ug_m3=paired_delta, min_days=30,min_months=9))
summary=pd.DataFrame(summ)
summary.to_csv(out/'_summary_temp.csv',index=False)
print(summary.to_string(index=False))
print('long rows',len(long),'policies',long.groupby('selection_policy').size().to_dict())
print('PA size',len(D),'unique sites',D.groupby(['county_fips','site_num']).ngroups,'county',D.county_fips.nunique(),'coord ranges',D.latitude.min(),D.latitude.max(),D.longitude.min(),D.longitude.max())
print('source hash',hashlib.sha256(f.read_bytes()).hexdigest())
print('per duration values',D.groupby('sample_duration').pm25_daily_mean.agg(['count','mean','min','max']).to_string())
# exact duplicate key repeated within duration
print('dup incl duration',D.duplicated(['state_fips','county_fips','site_num','poc','date_local','sample_duration']).sum())