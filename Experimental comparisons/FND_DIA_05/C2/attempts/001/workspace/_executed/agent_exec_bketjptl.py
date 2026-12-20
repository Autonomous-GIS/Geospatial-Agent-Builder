import os,pathlib,pandas as pd
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); w=D[(D.state_fips==53)&D.date_local.str.startswith('2024')&D.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy(); w['date']=pd.to_datetime(w.date_local); w['pr']=w.sample_duration.map({'24 HOUR':1,'24-HR BLK AVG':2}); w=w.sort_values(['county_fips','site_num','poc','date','pr']).drop_duplicates(['state_fips','county_fips','site_num','poc','date'],keep='last'); sd=w.groupby(['county_fips','site_num','date']).pm25_daily_mean.mean().reset_index(name='site_day');
print(sd.groupby('county_fips').site_day.quantile([.5,.9,.95,.99]).unstack().round(2).to_string())
print('event pcts in site-day pooling')
for c,v in [(53,76.9),(77,58.3),(47,35.9)]:
 a=sd[sd.county_fips==c].site_day; print(c,'p95',a.quantile(.95),'max',a.max(),'q rank max',a.rank(pct=True).max())
