import pandas as pd,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
q=D[D.state_fips.isin([42,53])&D.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])].copy(); q['year']=q.date_local.dt.year
print('raw retained by state/year')
print(q.groupby(['state_fips','year']).size().to_string())
print('station-days collapsed')
sd=q.groupby(['state_fips','county_fips','site_num','date_local','year']).pm25_daily_mean.mean().reset_index()
print(sd.groupby(['state_fips','year']).size().to_string())
print('raw PAWA duration count',q.sample_duration.value_counts().to_dict())
print('raw 1hour',sum(D.sample_duration=='1 HOUR'))
print('file row metrics',len(D))
