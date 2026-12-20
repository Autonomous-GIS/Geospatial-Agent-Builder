import pandas as pd, numpy as np, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'; d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); d['year']=d.date.dt.year; pa=d[d.state_fips.eq(42)].copy()
# daily duplicate duration relationships
wide=pa[pa.sample_duration.isin(['1 HOUR','24-HR BLK AVG'])].pivot(index=['county_fips','site_num','poc','date_local'],columns='sample_duration',values='pm25_daily_mean').dropna()
diff=(wide['1 HOUR']-wide['24-HR BLK AVG']).abs()
print('paired duration records',len(wide),'mean abs difference',diff.mean(),'median',diff.median(),'p95',diff.quantile(.95),'max',diff.max(),'exact/equal <=0.1',int((diff<=.1).sum()), 'fraction',float((diff<=.1).mean()))
for dur,g in pa.groupby('sample_duration'):
 print('\n',dur)
 for year,gg in g.groupby('year'):
  print(year,'n',len(gg),'site-days',gg[['county_fips','site_num','poc','date_local']].drop_duplicates().shape[0], 'dates',gg.date.nunique(),'days year',365+(year==2024),'meanobsc',gg.observation_count.mean(),'p95',gg.pm25_daily_mean.quantile(.95),'gt100',int((gg.pm25_daily_mean>100).sum()),'gt35',int((gg.pm25_daily_mean>35).sum()),'mean',gg.pm25_daily_mean.mean(),'median',gg.pm25_daily_mean.median(),'monthly counts',gg.groupby(gg.date.dt.month).size().tolist())
# compare overall common paired delta and outlier contribution
for dur,g in pa.groupby('sample_duration'):
 print('duration',dur)
 for year in [2023,2024]:
  gg=g[g.year.eq(year)]; print(year,'sum',gg.pm25_daily_mean.sum(),'gt100 value sum',gg.loc[gg.pm25_daily_mean.gt(100),'pm25_daily_mean'].sum(), 'june mean',gg.loc[gg.date.dt.month.eq(6),'pm25_daily_mean'].mean(),'june count',gg.date.dt.month.eq(6).sum())
