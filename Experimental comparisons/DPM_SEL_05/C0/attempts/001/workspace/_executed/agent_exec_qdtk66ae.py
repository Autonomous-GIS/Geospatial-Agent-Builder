import os,pandas as pd
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str}); d['year']=pd.to_datetime(d.date_local).dt.year
p=d[(d.state_fips=='42')&(d.year==2024)&(d.sample_duration=='1 HOUR')]
s=p.groupby(['county_fips','site_num']).date_local.nunique()
print('sites',len(s),'distribution',s.describe().to_dict(),'sites <275',sum(s<275))
print(s.to_string())