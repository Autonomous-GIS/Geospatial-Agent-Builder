import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date_local']=pd.to_datetime(d.date_local)
x=d[(d.state_fips==12)&d.county_fips.isin([11,86])&(d.date_local.dt.year==2024)].copy();x['county']=x.county_fips.map({11:'Broward',86:'Miami-Dade'})
for dur,z in [('24-HR BLK AVG',x[x.sample_duration=='24-HR BLK AVG']),('1 HOUR',x[x.sample_duration=='1 HOUR']),('all 24hour',x[x.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])])]:
 sd=z.groupby(['county','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
 print('\n',dur)
 print(z.groupby(['county','site_num','poc']).size().to_string())
 print('site stats',sd.groupby(['county','site_num']).pm25_daily_mean.agg(['count','mean','median','std','max']).to_string())
 print('obs weight mean',z.groupby('county').pm25_daily_mean.mean().to_dict(),'site-day',sd.groupby('county').pm25_daily_mean.mean().to_dict(),'site avg',sd.groupby(['county','site_num']).pm25_daily_mean.mean().groupby('county').mean().to_dict())
