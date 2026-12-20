import pandas as pd, numpy as np, os
from pathlib import Path
src=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
out=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(src)
df['date']=pd.to_datetime(df['date_local'], errors='coerce'); df['year']=df['date'].dt.year
pa=df.loc[df.state_fips.eq(42)].copy()
# Paired 1-hour and block-average rows at same county/site/POC/date represent two encodings
# of the same daily series; use the block average once, retaining standalone 1-HOUR and 24-HOUR rows.
key=['county_fips','site_num','poc','date']
has_block=pa['sample_duration'].eq('24-HR BLK AVG').groupby([pa[c] for c in key]).transform('any')
clean=pa.loc[~(pa['sample_duration'].eq('1 HOUR') & has_block)].copy()
# Site-date weighting: average POCs / durations (post dedup) within site-day, then average daily values per site/year.
sd=clean.groupby(['county_fips','site_num','year','date'],as_index=False).agg(
    site_day_pm25=('pm25_daily_mean','mean'), n_pocs=('poc','nunique'), n_records=('pm25_daily_mean','size'))
site_year=sd.groupby(['county_fips','site_num','year'],as_index=False).agg(
    annual_site_day_mean=('site_day_pm25','mean'), reporting_days=('date','nunique'),
    site_day_records=('site_day_pm25','size'), mean_pocs_per_site_day=('n_pocs','mean'))
# counts and duration distribution by site/year
rawcnt=pa.groupby(['county_fips','site_num','year']).size().rename('raw_rows').reset_index()
cleancnt=clean.groupby(['county_fips','site_num','year']).size().rename('deduplicated_records').reset_index()
dur=pa.groupby(['county_fips','site_num','year','sample_duration']).size().unstack('sample_duration',fill_value=0).reset_index()
# normalize column labels
for col in ['1 HOUR','24 HOUR','24-HR BLK AVG']:
    if col not in dur: dur[col]=0
# metrics to wide outputs
metrics=['annual_site_day_mean','reporting_days','site_day_records','mean_pocs_per_site_day']
wide=site_year.pivot(index=['county_fips','site_num'],columns='year',values=metrics)
wide.columns=[f'{a}_{b}' for a,b in wide.columns]
wide=wide.reset_index()
# raw and cleaned counts, duration count pivots
for frame,val,name in [(rawcnt,'raw_rows','raw_rows'),(cleancnt,'deduplicated_records','deduplicated_records')]:
    z=frame.pivot(index=['county_fips','site_num'],columns='year',values=val).fillna(0)
    z.columns=[f'{name}_{int(y)}' for y in z.columns]; wide=wide.merge(z.reset_index(),on=['county_fips','site_num'],how='left')
for col,lab in [('1 HOUR','1h_rows'),('24 HOUR','24h_rows'),('24-HR BLK AVG','block_avg_rows')]:
    z=dur.pivot(index=['county_fips','site_num'],columns='year',values=col).fillna(0)
    z.columns=[f'{lab}_{int(y)}' for y in z.columns]; wide=wide.merge(z.reset_index(),on=['county_fips','site_num'],how='left')
# stable site coordinates (one record per site)
coords=pa.groupby(['county_fips','site_num'],as_index=False).agg(latitude=('latitude','median'),longitude=('longitude','median'),poc_count=('poc','nunique'))
wide=wide.merge(coords,on=['county_fips','site_num'],how='left')
wide['annual_mean_change_2024_minus_2023']=wide['annual_site_day_mean_2024']-wide['annual_site_day_mean_2023']
wide['annual_mean_pct_change']=100*wide['annual_mean_change_2024_minus_2023']/wide['annual_site_day_mean_2023']
wide=wide.rename(columns={'county_fips':'county_fips_3digit','site_num':'site_number'})
order=['county_fips_3digit','site_number','latitude','longitude','poc_count',
       'annual_site_day_mean_2023','annual_site_day_mean_2024','annual_mean_change_2024_minus_2023','annual_mean_pct_change',
       'reporting_days_2023','reporting_days_2024','site_day_records_2023','site_day_records_2024',
       'raw_rows_2023','raw_rows_2024','deduplicated_records_2023','deduplicated_records_2024',
       '1h_rows_2023','1h_rows_2024','24h_rows_2023','24h_rows_2024','block_avg_rows_2023','block_avg_rows_2024',
       'mean_pocs_per_site_day_2023','mean_pocs_per_site_day_2024']
wide=wide[order].sort_values(['county_fips_3digit','site_number'])
wide.to_csv(out/'pa_pm25_review.csv',index=False,float_format='%.4f')
print('wrote',out/'pa_pm25_review.csv','rows',len(wide),'all sites both years',wide[['annual_site_day_mean_2023','annual_site_day_mean_2024']].notna().all(axis=1).sum())