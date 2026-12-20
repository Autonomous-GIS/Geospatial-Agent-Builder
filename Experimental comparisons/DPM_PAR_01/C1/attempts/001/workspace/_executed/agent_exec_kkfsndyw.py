import os, pandas as pd, numpy as np, hashlib, json
from pathlib import Path
src=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
out=Path(os.environ['AGENT_WORKSPACE'])
d=pd.read_csv(src)
# Preserve source unchanged; use only PA (state FIPS 42) and dates in 2023-24.
d['date_parsed']=pd.to_datetime(d['date_local'],format='%Y-%m-%d',errors='coerce')
x=d[(d.state_fips==42)&d.date_parsed.ge('2023-01-01')&d.date_parsed.lt('2025-01-01')].copy()
x['year']=x.date_parsed.dt.year
# Policies return selected rows; hourly completeness criterion acts only on 1 HOUR duration.
policies={
 'primary_all_daily_hourly_ge18': ('24-HR BLK AVG and 24 HOUR records, plus 1 HOUR daily means with at least 18 contributing hourly observations; collapse POCs/durations to one site-day.', x[(x.sample_duration!='1 HOUR') | (x.observation_count>=18)].copy(), 0),
 'block_average_only': ('Only 24-HR BLK AVG records; collapse POCs to one site-day.', x[x.sample_duration=='24-HR BLK AVG'].copy(),0),
 '24_hour_duration_only': ('Only records with sample_duration exactly 24 HOUR; collapse POCs to one site-day.', x[x.sample_duration=='24 HOUR'].copy(),0),
 'hourly_derived_ge18': ('Only 1 HOUR duration daily means with at least 18 contributing hourly observations; collapse POCs to one site-day.', x[(x.sample_duration=='1 HOUR')&(x.observation_count>=18)].copy(),0),
 'hourly_derived_any_count': ('Only 1 HOUR duration daily means, regardless of observation_count; exploratory completeness sensitivity, not preferred.', x[x.sample_duration=='1 HOUR'].copy(),0),
 'primary_min150_site_days': ('Primary source selection, but retain a site-year only when it has at least 150 distinct site-days.', x[(x.sample_duration!='1 HOUR') | (x.observation_count>=18)].copy(),150),
}
# Shared stable station identity is county + site within PA; no crosswalk was available.
sitekeys=['county_fips','site_num']
records=[]
summary=[]
for name,(desc,sel,min_days) in policies.items():
    # One daily value per station/date: arithmetic mean across available POCs and selected duration rows.
    day=sel.groupby(['year']+sitekeys+['date_local'],as_index=False).agg(
        site_day_pm25=('pm25_daily_mean','mean'), source_record_count=('pm25_daily_mean','size'),
        n_unique_poc=('poc','nunique'), latitude=('latitude','first'), longitude=('longitude','first'))
    sy=day.groupby(['year']+sitekeys,as_index=False).agg(
        site_year_mean_ug_m3=('site_day_pm25','mean'), site_days=('date_local','nunique'),
        min_date=('date_local','min'), max_date=('date_local','max'),
        site_day_sd_ug_m3=('site_day_pm25','std'), latitude=('latitude','first'), longitude=('longitude','first'))
    if min_days:
        sy=sy[sy.site_days>=min_days].copy()
    for _,r in sy.iterrows():
        records.append(dict(record_type='site_year',policy=name,year=int(r.year),county_fips=int(r.county_fips),site_num=int(r.site_num),site_id=f"42-{int(r.county_fips):03d}-{int(r.site_num):04d}",latitude=r.latitude,longitude=r.longitude,site_year_mean_ug_m3=r.site_year_mean_ug_m3,site_days=int(r.site_days),site_day_sd_ug_m3=r.site_day_sd_ug_m3,first_date=r.min_date,last_date=r.max_date,site_count=np.nan,site_day_count=np.nan,state_mean_equal_site_ug_m3=np.nan,state_mean_pooled_site_day_ug_m3=np.nan,state_median_site_year_mean_ug_m3=np.nan,paired_common_site_change_2024_minus_2023_ug_m3=np.nan,paired_common_site_count=np.nan))
    # State estimates: equal-weight site-year mean vs pooled daily site-day mean.
    for yr in [2023,2024]:
        s=sy[sy.year==yr]
        dy=day[day.year==yr]
        if min_days:
            allow=set(zip(s.county_fips,s.site_num)); dy=dy[dy.apply(lambda r:(r.county_fips,r.site_num) in allow,axis=1)]
        eq=s.site_year_mean_ug_m3.mean() if len(s) else np.nan
        pooled=dy.site_day_pm25.mean() if len(dy) else np.nan
        summary.append({'policy':name,'year':yr,'desc':desc,'site_count':len(s),'site_day_count':int(dy.shape[0]),'state_mean_equal_site_ug_m3':eq,'state_mean_pooled_site_day_ug_m3':pooled,'state_median_site_year_mean_ug_m3':s.site_year_mean_ug_m3.median() if len(s) else np.nan,'min_site_days':int(s.site_days.min()) if len(s) else np.nan,'median_site_days':float(s.site_days.median()) if len(s) else np.nan,'max_site_days':int(s.site_days.max()) if len(s) else np.nan})
    wide=sy.pivot_table(index=sitekeys,columns='year',values='site_year_mean_ug_m3')
    common=wide.dropna(subset=[2023,2024]) if 2023 in wide and 2024 in wide else wide.iloc[0:0]
    paired=(common[2024]-common[2023]).mean() if len(common) else np.nan
    for row in summary[-2:]:
        row['paired_common_site_change_2024_minus_2023_ug_m3']=paired
        row['paired_common_site_count']=len(common)
# output summary and site rows common column order
cols=['record_type','policy','year','county_fips','site_num','site_id','latitude','longitude','site_year_mean_ug_m3','site_days','site_day_sd_ug_m3','first_date','last_date','site_count','site_day_count','state_mean_equal_site_ug_m3','state_mean_pooled_site_day_ug_m3','state_median_site_year_mean_ug_m3','paired_common_site_change_2024_minus_2023_ug_m3','paired_common_site_count']
site_df=pd.DataFrame(records)
ss=pd.DataFrame(summary)
summary_rows=[]
for _,r in ss.iterrows():
 summary_rows.append(dict(record_type='state_year_summary',policy=r.policy,year=int(r.year),county_fips=np.nan,site_num=np.nan,site_id='',latitude=np.nan,longitude=np.nan,site_year_mean_ug_m3=np.nan,site_days=np.nan,site_day_sd_ug_m3=np.nan,first_date='',last_date='',site_count=int(r.site_count),site_day_count=int(r.site_day_count),state_mean_equal_site_ug_m3=r.state_mean_equal_site_ug_m3,state_mean_pooled_site_day_ug_m3=r.state_mean_pooled_site_day_ug_m3,state_median_site_year_mean_ug_m3=r.state_median_site_year_mean_ug_m3,paired_common_site_change_2024_minus_2023_ug_m3=r.paired_common_site_change_2024_minus_2023_ug_m3,paired_common_site_count=int(r.paired_common_site_count)))
res=pd.concat([site_df,pd.DataFrame(summary_rows)],ignore_index=True)[cols]
res.to_csv(out/'pa_pm25_analysis.csv',index=False,float_format='%.6f')
print('rows',len(res),'site-year',len(site_df),'summaries',len(summary_rows))
print(ss[['policy','year','site_count','site_day_count','state_mean_equal_site_ug_m3','state_mean_pooled_site_day_ug_m3','paired_common_site_change_2024_minus_2023_ug_m3','paired_common_site_count']].to_string(index=False,float_format=lambda v:f'{v:.3f}'))
print('hash',hashlib.sha256(src.read_bytes()).hexdigest())
print('size', (out/'pa_pm25_analysis.csv').stat().st_size)
