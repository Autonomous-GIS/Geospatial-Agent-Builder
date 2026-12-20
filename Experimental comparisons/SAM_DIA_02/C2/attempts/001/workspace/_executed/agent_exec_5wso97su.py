import pandas as pd,pathlib,os
D=pd.read_csv(pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'); d=D[(D.state_fips==42)&(D.sample_duration=='24 HOUR')].copy(); d['year']=pd.to_datetime(d.date_local).dt.year
# show common sites with >300 each or representative and count spacing monthly
for keys,g in d.groupby(['county_fips','site_num','poc']):
 if g.year.nunique()==2:
  c=g.groupby('year').date_local.nunique()
  if c.min()>=100:
   print(keys,c.to_dict(),
    {yr: pd.Series(pd.to_datetime(gg.date_local).sort_values().diff().dt.days.dropna().values).value_counts().head(3).to_dict() for yr,gg in g.groupby('year')})
