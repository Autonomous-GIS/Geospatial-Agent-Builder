import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local); d=d[(d.state_fips==12)&d.date_local.dt.year.isin([2023,2024])]
# primary daily durations only
q=d[d.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy(); q['year']=q.date_local.dt.year
# daily site-level average across POC/durations
sd=q.groupby(['year','county_fips','site_num','date_local'],as_index=False).agg(day_pm=('pm25_daily_mean','mean'),latitude=('latitude','first'),longitude=('longitude','first'))
s=sd.groupby(['year','county_fips','site_num'],as_index=False).agg(mean=('day_pm','mean'),days=('day_pm','size'),latitude=('latitude','first'),longitude=('longitude','first'))
print(s.groupby('year').agg(n=('site_num','count'),mean=('mean','mean'),min=('mean','min'),max=('mean','max'),total_days=('days','sum')).to_string())
print(s.sort_values('mean',ascending=False).head(10).to_string(index=False))
print('sites per years',s.groupby('year').size())