import pandas as pd, numpy as np, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy()
print('daily duplicate patterns per same site/poc/date/duration:')
g=pa.groupby(['county_fips','site_num','poc','date','sample_duration']).size(); print(g.value_counts().to_dict())
print('Same site/poc/date duration pairs:')
print(pa.groupby(['county_fips','site_num','poc','date']).sample_duration.agg(lambda x: '+'.join(sorted(x))).value_counts().to_dict())
# compare paired 1h and blk
idx=['county_fips','site_num','poc','date']
w=pa.pivot_table(index=idx,columns='sample_duration',values='pm25_daily_mean',aggfunc='mean')
for a,b in [('1 HOUR','24-HR BLK AVG'),('24 HOUR','24-HR BLK AVG'),('1 HOUR','24 HOUR')]:
 if a in w and b in w:
  x=w.dropna(subset=[a,b]); delta=x[a]-x[b]
  print(a,b,'n',len(x),'absdiff med/max',delta.abs().median(),delta.abs().max(),'mean diff',delta.mean(),'equal rounded 1dp', (delta.abs()<.05).mean())
print('high values sorted')
print(pa.nlargest(15,'pm25_daily_mean')[['county_fips','site_num','poc','date_local','pm25_daily_mean','sample_duration','observation_count']].to_string(index=False))