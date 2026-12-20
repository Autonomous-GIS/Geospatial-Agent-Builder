import os,pandas as pd,numpy as np
from scipy.stats import spearmanr,pearsonr
D=os.environ['AGENT_DATA_DIR'];W=os.environ['AGENT_WORKSPACE']; df=pd.read_csv(os.path.join(D,'pm25_daily.csv'));df['date']=pd.to_datetime(df.date_local); df=df[(df.state_fips==53)&(df.county_fips==33)&(df.date.dt.year==2024)]
r=pd.read_csv(os.path.join(W,'results.csv'))
for name,sub in [('all',df),('24hr',df[df.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]),('block',df[df.sample_duration=='24-HR BLK AVG']),('hourly',df[df.sample_duration=='1 HOUR'])]:
 sd=sub.groupby(['site_num','date']).pm25_daily_mean.mean().groupby('site_num').agg(['mean','count']).reset_index()
 x=sd.merge(r[['site_num','developed_pct_1000m']],on='site_num')
 print(name,x[['site_num','mean','count']].to_dict('records'), 'rho/r',spearmanr(x.developed_pct_1000m,x['mean']).statistic,pearsonr(x.developed_pct_1000m,x['mean']).statistic)
