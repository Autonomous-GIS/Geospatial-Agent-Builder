import pandas as pd, os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
p=D[D.state_fips.eq(42)].copy(); p['year']=pd.to_datetime(p.date_local).dt.year
print(p.groupby(['year','sample_duration']).agg(rows=('pm25_daily_mean','size'),sites=('site_num','nunique'),pocs=('poc','nunique'),avg_obs=('observation_count','mean'),median=('pm25_daily_mean','median'),mean=('pm25_daily_mean','mean')).to_string())
print('\nSite-date multiplicity',p.groupby(['county_fips','site_num','date_local']).size().value_counts().sort_index().to_dict())
# sampled examples site dates with multiples
ix=p.groupby(['county_fips','site_num','date_local']).size(); keys=ix[ix>1].index[:5]
for k in keys:
 print('\n',k); print(p[(p.county_fips==k[0])&(p.site_num==k[1])&(p.date_local==k[2])][['poc','date_local','pm25_daily_mean','sample_duration','observation_count']].to_string(index=False))
print('\n duration by site year coverage')
print(p.groupby(['year','sample_duration']).date_local.nunique().to_string())
print('daily calendar coverage # unique dates per yr',p.groupby('year').date_local.nunique().to_dict())