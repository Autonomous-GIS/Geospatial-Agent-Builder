import os,pandas as pd,geopandas as gpd
from pathlib import Path
from scipy.stats import pearsonr,spearmanr
r=Path(os.environ['AGENT_DATA_DIR']); p=pd.read_csv(r/'pm25_daily.csv',parse_dates=['date_local']); a=pd.read_csv(r/'acs_fl.csv');
q=p[(p.state_fips==12)&(p.sample_duration=='24-HR BLK AVG')].copy(); q['year']=q.date_local.dt.year
keys=['county_fips','site_num','latitude','longitude','year','date_local']; d=q.groupby(keys,as_index=False).pm25_daily_mean.mean()
s=d.groupby(['county_fips','site_num','latitude','longitude','year'],as_index=False).pm25_daily_mean.mean()
c=s.groupby(['county_fips','year'],as_index=False).pm25_daily_mean.mean()
po=a[a.state==12].groupby('county',as_index=False).agg(den=('poverty_universe_est','sum'),num=('below_poverty_est','sum')); po['poverty_rate_pct']=100*po.num/po.den
for y in [2023,2024]:
 x=c[c.year==y].merge(po,left_on='county_fips',right_on='county',validate='one_to_one')
 print(y,'N',len(x),'pearson',pearsonr(x.poverty_rate_pct,x.pm25_daily_mean).statistic,'spearman',spearmanr(x.poverty_rate_pct,x.pm25_daily_mean).statistic,'counties',x.county_fips.tolist())
