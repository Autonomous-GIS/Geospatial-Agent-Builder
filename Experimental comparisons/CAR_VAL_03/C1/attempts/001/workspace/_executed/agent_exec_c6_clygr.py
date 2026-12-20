import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
k=d[(d.state_fips==53)&(d.county_fips==33)&d.date_local.str.startswith('2024')]
q=k[k.sample_duration.isin(['24 HOUR','24-HR BLK AVG']) & k.pm25_daily_mean.notna()]
print(q.groupby('site_num').agg(days=('date_local','nunique'),rows=('date_local','size'),pocs=('poc','nunique')).assign(pct=lambda x:x.days/366*100).to_string())
print('site coords')
print(k.groupby('site_num').agg(lat=('latitude','median'),lon=('longitude','median'),n=('date_local','size')).to_string())
