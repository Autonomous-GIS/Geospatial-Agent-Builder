import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
s=d[(d.state_fips==53)&(d.county_fips==33)&d.date_local.str.startswith('2024')].copy()
s['date_local']=pd.to_datetime(s.date_local)
print(s.groupby('site_num').agg(rows=('date_local','size'), unique_dates=('date_local','nunique'), pocs=('poc','nunique'), lat=('latitude','first'),lon=('longitude','first'),duration=('sample_duration',lambda x: ','.join(sorted(x.unique())))).to_string())
print('duplicated rows on physical site/day',s.duplicated(['site_num','date_local']).sum())
print('coordinates per site',s.groupby('site_num')[['latitude','longitude']].nunique().max(axis=1).to_dict())
