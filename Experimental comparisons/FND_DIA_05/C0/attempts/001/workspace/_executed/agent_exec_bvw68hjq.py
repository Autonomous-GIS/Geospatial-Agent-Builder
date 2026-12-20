import pandas as pd, os
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/pm25_daily.csv'); w=x[(x.state_fips==53)&(x.date_local.str.startswith('2024'))&(x.sample_duration=='24-HR BLK AVG')].copy()
w['county_fips']=w.county_fips.astype(int)
sd=w.groupby(['county_fips','site_num','date_local'],as_index=False).agg(pm25_daily_mean=('pm25_daily_mean','mean'),poc_n=('poc','nunique'))
mx=sd.loc[sd.groupby('county_fips').pm25_daily_mean.idxmax()]
print(mx.sort_values('pm25_daily_mean',ascending=False).head(8).to_string(index=False))
print('all support')
print(sd.groupby('county_fips').agg(site_days=('date_local','size'),days=('date_local','nunique'),sites=('site_num','nunique'),avg_vals=('pm25_daily_mean','mean'),max_val=('pm25_daily_mean','max')).to_string())
