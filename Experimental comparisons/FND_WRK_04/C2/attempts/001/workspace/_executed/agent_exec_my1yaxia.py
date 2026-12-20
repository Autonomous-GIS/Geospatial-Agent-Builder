import pandas as pd, pathlib, os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
s=D[(D.state_fips==42)&(D.site_num==1)&(D.poc==7)&(D.date_local=='2023-01-01')]
print(s.to_string(index=False))
for st in ['24-HR BLK AVG','24 HOUR','1 HOUR']:
 x=D[D.sample_duration==st]
 print(st,'rows',len(x),'unique site-date-poc',x.groupby(['state_fips','county_fips','site_num','poc','date_local']).ngroups,'duplicates by key',x.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
 print(x.pm25_daily_mean.describe(percentiles=[.01,.5,.99]).to_dict())
