import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&(d.county_fips.isin([11,86]))&(d.date_local.dt.year==2024)].copy()
print('rows',len(x));
for c,g in x.groupby('county_fips'):
 print('\ncounty',c,'sites',g.site_num.nunique(),'pocs',g[['site_num','poc']].drop_duplicates().shape[0], 'dates',g.date_local.nunique(), 'durations',g.sample_duration.value_counts().to_dict())
 print(g.groupby(['site_num','poc']).agg(lat=('latitude','first'),lon=('longitude','first'),n=('date_local','size'),mind=('date_local','min'),maxd=('date_local','max'),mean=('pm25_daily_mean','mean'),sd=('pm25_daily_mean','std'),ocmed=('observation_count','median'),dur=('sample_duration',lambda z:','.join(z.unique()))).to_string())