import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
x=x[(x.state_fips==48)&(x.county_fips==453)&(x.date_local.dt.year==2024)]
print(pd.crosstab(x.site_num,x.sample_duration)); print(x.groupby('site_num').poc.unique())