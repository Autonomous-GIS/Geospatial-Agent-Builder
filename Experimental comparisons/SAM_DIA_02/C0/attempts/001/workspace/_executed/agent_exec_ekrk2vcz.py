import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(f);d=d[d.state_fips==42];d['year']=pd.to_datetime(d.date_local).dt.year
x=d[d.year.isin([2023,2024])]
for dur,g in x.groupby('sample_duration'):
 a=g.groupby(['county_fips','site_num','poc','year']).date_local.nunique().unstack(fill_value=0)
 if 2023 not in a:a[2023]=0
 if 2024 not in a:a[2024]=0
 print(dur,'streams',len(a),'both>=274',((a[2023]>=274)&(a[2024]>=275)).sum(),'ranges',a[2023].min(),a[2023].max(),a[2024].min(),a[2024].max())
