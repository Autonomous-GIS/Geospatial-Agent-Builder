import pandas as pd, os
f=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); fl=f[f.state_fips==12]
for dur,g in fl.groupby('sample_duration'):
 print(dur,'n',len(g),'count sites',g.groupby(['county_fips','site_num']).ngroups,'dates/site avg',g.groupby(['county_fips','site_num','poc']).date_local.nunique().describe().to_dict())
print(fl[fl.sample_duration=='24 HOUR'].groupby(['county_fips','site_num']).agg(n=('date_local','size'),poc=('poc','nunique'),start=('date_local','min'),end=('date_local','max')).to_string())