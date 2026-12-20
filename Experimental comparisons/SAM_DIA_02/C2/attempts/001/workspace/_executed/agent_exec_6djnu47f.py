import pandas as pd, os, pathlib
f=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
d=pd.read_csv(f); d=d[d.state_fips.eq(42)].copy(); d['year']=pd.to_datetime(d.date_local).dt.year
# pairs of site POC duration to counts by year
z=d.groupby(['county_fips','site_num','poc','sample_duration','year']).agg(n=('pm25_daily_mean','size'),dates=('date_local','nunique'),min_date=('date_local','min'),max_date=('date_local','max'),mean=('pm25_daily_mean','mean'),lat_n=('latitude','nunique'),lon_n=('longitude','nunique')).reset_index()
print('duration per POC',d.groupby(['poc','sample_duration']).size().to_string())
print('duration year',d.groupby(['sample_duration','year']).size().to_string())
print('sitePOC durations both year count')
q=z.groupby(['county_fips','site_num','poc','sample_duration']).year.agg(list)
print('common strata',sum(set(v)=={2023,2024} for v in q))
print('all pairs total',len(q),'only one yr',sum(len(v)==1 for v in q))
# duplicate site-poc-date, per duration and across durations
key=['county_fips','site_num','poc','date_local']
print('duplicate key rows',int(d.duplicated(key,keep=False).sum()),'duplicate key groups',int(d.duplicated(key,keep=False).groupby([d.county_fips,d.site_num]).sum().sum()))
print('site/date duplicates across POC', d.duplicated(['county_fips','site_num','date_local'],keep=False).sum())
# yearly site coverage, daily count and distinct dates, months represented
s=d.groupby(['county_fips','site_num','year']).agg(records=('date_local','size'),dates=('date_local','nunique'),months=('date_local',lambda x: pd.to_datetime(x).dt.month.nunique())).reset_index()
print('sites with records both years',int((s.groupby(['county_fips','site_num']).year.nunique()==2).sum()))
print('overall site coverage ranges yearly',s.groupby('year')[['records','dates','months']].agg(['min','median','max']).to_string())
print('Sample strata')
print(z[(z.poc.isin([7,27]))].head(30).to_string(index=False))
