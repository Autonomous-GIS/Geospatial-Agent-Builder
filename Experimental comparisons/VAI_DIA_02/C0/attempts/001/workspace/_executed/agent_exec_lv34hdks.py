import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p); d['date']=pd.to_datetime(d.date_local); pa=d[d.state_fips==42].copy()
g=pa.groupby(['county_fips','site_num','poc','date']).size(); print(g.value_counts().head().to_dict()); k=g[g>1].index[0]; print('key',k); print(pa[(pa.county_fips==k[0])&(pa.site_num==k[1])&(pa.poc==k[2])&(pa.date==k[3])].to_string(index=False))
# representative per station/year duration/POC
print('\nPOC durations by year:')
print(pd.crosstab([pa.year,pa.poc],pa.sample_duration).to_string())