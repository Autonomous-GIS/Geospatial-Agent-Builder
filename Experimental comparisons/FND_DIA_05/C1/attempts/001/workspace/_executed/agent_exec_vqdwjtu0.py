import pandas as pd, numpy as np, os,json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
d=pd.read_csv(D/'pm25_daily.csv',parse_dates=['date_local'])
w=d[(d.state_fips==53)&(d.date_local.dt.year==2024)&d.pm25_daily_mean.notna()].copy()
keys=['county_fips','site_num','date_local']
sd=w.groupby(keys,as_index=False).agg(site_day=('pm25_daily_mean','mean'), raw_rows=('pm25_daily_mean','size'), n_poc=('poc','nunique'))
site=sd.groupby(['county_fips','site_num'],as_index=False).agg(site_mean=('site_day','mean'),site_days=('site_day','size'),site_dates=('date_local','nunique'))
county=sd.groupby('county_fips').agg(peak=('site_day','max'),site_days=('site_day','size'),county_dates=('date_local','nunique')).join(site.groupby('county_fips').agg(n_sites=('site_num','nunique'),typical=('site_mean','mean'),min_site_days=('site_days','min'),max_site_days=('site_days','max')))
county['peak_rank']=county.peak.rank(method='min',ascending=False).astype(int); county['typical_rank']=county.typical.rank(method='min',ascending=False).astype(int)
# maximum details
ix=sd.groupby('county_fips').site_day.idxmax(); maxima=sd.loc[ix,['county_fips','site_num','date_local','site_day']].set_index('county_fips')
county=county.join(maxima[['site_num','date_local']].rename(columns={'site_num':'peak_site_num','date_local':'peak_date'}))
# names
geo=json.load(open(D/'counties.geojson')); names={int(f['properties']['COUNTYFP']):f['properties']['NAME'] for f in geo['features'] if f['properties']['STATEFP']=='53'}
county['county_name']=[names.get(int(i)) for i in county.index]
print(county.sort_values('peak_rank').to_string())
print('spearman',county.peak.corr(county.typical,method='spearman'),'pearson',county.peak.corr(county.typical))
print('sum abs rank difference',abs(county.peak_rank-county.typical_rank).sum(),'mean',abs(county.peak_rank-county.typical_rank).mean())
print('filtered sample duration row counts')
print(w.sample_duration.value_counts())
print('peak rank alternate row max')
rowmax=w.groupby('county_fips').pm25_daily_mean.max().rank(ascending=False,method='min'); print(rowmax)
print('raw-row mean county rank')
print(w.groupby('county_fips').pm25_daily_mean.mean().rank(ascending=False,method='min'))