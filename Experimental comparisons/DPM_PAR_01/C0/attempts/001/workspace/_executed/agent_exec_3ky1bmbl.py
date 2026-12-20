import pandas as pd,numpy as np,os
r=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'));r=r[r.state_fips.eq(42)].copy();r['date_local']=pd.to_datetime(r.date_local);r=r[r.date_local.dt.year.isin([2023,2024])];S=['state_fips','county_fips','site_num'];x=r[r.units.eq('Micrograms/cubic meter (LC)')&r.pm25_daily_mean.notna()&r.pm25_daily_mean.ge(0)&r.sample_duration.isin(['1 HOUR','24 HOUR','24-HR BLK AVG'])&(~r.sample_duration.eq('1 HOUR')|r.observation_count.ge(18))].copy();x['p']=x.sample_duration.map({'24-HR BLK AVG':0,'24 HOUR':1,'1 HOUR':2});x=x.sort_values('p').drop_duplicates(S+['poc','date_local']);print(x.sample_duration.value_counts().to_dict());
# all 1 hour-only POC dates count
raw=r[r.sample_duration.eq('1 HOUR') & r.observation_count.ge(18)]
other=r[r.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
key=S+['poc','date_local'];print('hour rows',len(raw),'hour keys with 24h counterpart',raw.merge(other[key].drop_duplicates(),on=key,how='inner').shape[0], 'only',len(raw.merge(other[key].drop_duplicates(),on=key,how='left',indicator=True).query("_merge=='left_only'")))
