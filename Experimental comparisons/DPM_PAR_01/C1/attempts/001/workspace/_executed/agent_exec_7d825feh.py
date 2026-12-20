import pandas as pd,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv');d=pd.read_csv(p)
x=d[(d.state_fips==42)&d.date_local.str[:4].isin(['2023','2024'])].copy(); x['year']=x.date_local.str[:4].astype(int)
x=x[(x.sample_duration!='1 HOUR')|(x.observation_count>=18)]
g=x.groupby(['year','county_fips','site_num','date_local'],as_index=False).pm25_daily_mean.mean()
c=g.groupby(['year','county_fips','site_num']).size()
for year in (2023,2024): print(year,c.loc[year].describe(percentiles=[.1,.25,.5,.75,.9]).to_dict(), 'site counts >30/60/90/150',[(n,int((c.loc[year]>=n).sum())) for n in (30,60,90,150)])