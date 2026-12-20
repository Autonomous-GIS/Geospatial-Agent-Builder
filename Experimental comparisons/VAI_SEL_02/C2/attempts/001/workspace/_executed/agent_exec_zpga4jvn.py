import os,pandas as pd, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,parse_dates=['date_local'])
w=df[df.state_fips.eq(53)].copy(); w['year']=w.date_local.dt.year
print('duration-year rows')
print(w.groupby(['year','sample_duration']).size().to_string())
print('site-year-duration site counts')
print(w.groupby(['year','sample_duration'])[['county_fips','site_num','poc']].apply(lambda g:len(g.drop_duplicates())).to_string())
print('observation count')
print(w.observation_count.describe(percentiles=[.25,.5,.75,.9,.99]).to_string())
print('obs count by duration',w.groupby('sample_duration').observation_count.agg(['min','median','mean','max']).to_string())
# unique location site metrics and same key duplicates by duration
key=['state_fips','county_fips','site_num','poc','date_local']
print('dupe by key-duration',w.duplicated(key+['sample_duration']).sum(),'dupes key',w.duplicated(key).sum())
print('duplicate key sizes',w.groupby(key).size().value_counts().head().to_dict())
print('same site/date multiple durations example')
g=w.groupby(key).filter(lambda x:len(x)>1)
print(g.head(12).to_string(index=False))
# yearly basic, site key summaries
print('year raw stats',w.groupby('year').pm25_daily_mean.agg(['count','mean','median','std','min','max']).to_string())
