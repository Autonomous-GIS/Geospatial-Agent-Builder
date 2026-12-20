import pandas as pd,os,numpy as np
D=os.environ['AGENT_DATA_DIR'];df=pd.read_csv(os.path.join(D,'pm25_daily.csv'));df['date']=pd.to_datetime(df.date_local)
x=df[(df.state_fips==48)&df.county_fips.isin([201,453])&(df.date.dt.year==2024)].copy()
# collapse POC per physical site/day
sd=x.groupby(['county_fips','site_num','date'],as_index=False).pm25_daily_mean.mean()
# summaries
for c,g in x.groupby('county_fips'):
 s=sd[sd.county_fips==c]
 site=s.groupby('site_num').pm25_daily_mean.mean()
 byday=s.groupby('date').pm25_daily_mean.mean()
 print('\n',c)
 print('raw row mean',g.pm25_daily_mean.mean(),'raw median',g.pm25_daily_mean.median(),'raw n',len(g))
 print('site-day mean',s.pm25_daily_mean.mean(),'median',s.pm25_daily_mean.median(),'n',len(s))
 print('equal site mean',site.mean(),'median site mean',site.median(),'site means',site.round(3).to_dict())
 print('daily county equal active-site mean mean',byday.mean(),'median',byday.median(),'day count',len(byday))
 print('site-day freq',s.groupby('site_num').size().to_dict())
 print('avg by month site weighted',s.assign(month=s.date.dt.month).groupby('month').pm25_daily_mean.mean().round(2).to_dict())
 print('POC dates duplicates', (g.groupby(['site_num','date']).size()>1).sum())
 # Date equal weight across all dates with site means? 
