import pandas as pd, pathlib, os
f=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
f['date_local']=pd.to_datetime(f.date_local)
pa=f[(f.state_fips.astype(int)==42)&(f.date_local.dt.year==2024)]
el=pa[pa.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])]
g=el.groupby(['state_fips','county_fips','site_num','date_local','poc']).agg(rows=('sample_duration','size'), dur=('sample_duration',lambda x:','.join(sorted(set(x)))))
print('eligible POC-date count multi rows',int((g.rows>1).sum()), 'of',len(g))
print(g[g.rows>1].head(20).to_string())
# site-day distribution source rows
