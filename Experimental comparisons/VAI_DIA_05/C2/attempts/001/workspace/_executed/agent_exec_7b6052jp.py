import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
d=pd.read_csv(p)
d['date_local']=pd.to_datetime(d.date_local, errors='coerce')
print('shape',d.shape,'date',d.date_local.min(),d.date_local.max(),'units',d.units.value_counts(dropna=False).to_dict(),'duration',d.sample_duration.value_counts(dropna=False).to_dict())
x=d[(d.state_fips==12)&(d.county_fips.isin([11,86]))&(d.date_local.dt.year==2024)].copy()
x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
print('target rows',len(x),'dates',x.date_local.min(),x.date_local.max(),'nan pm',x.pm25_daily_mean.isna().sum())
for c,z in x.groupby('county'):
 print('\n',c, 'sites',z.site_num.nunique(),'pocs',z[['site_num','poc']].drop_duplicates().shape[0], 'rows',len(z),'unique dates',z.date_local.nunique(),'all row days',z.date_local.nunique(), 'range',z.pm25_daily_mean.min(),z.pm25_daily_mean.max())
 print(z.groupby(['site_num','poc','latitude','longitude'],dropna=False).agg(rows=('date_local','size'),days=('date_local','nunique'),first=('date_local','min'),last=('date_local','max'),mean=('pm25_daily_mean','mean'),sd=('pm25_daily_mean','std'),obs=('observation_count','sum')).to_string())
print('dup unique site date poc',x.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('other vals',x[['observation_count','units','sample_duration']].drop_duplicates().to_string(index=False))