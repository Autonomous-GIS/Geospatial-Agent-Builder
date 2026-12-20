import pandas as pd,os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x=x[(x.state_fips==53)&(x.county_fips==33)&(pd.to_datetime(x.date_local).dt.year==2024)];
print(x.groupby(['site_num','sample_duration']).size().unstack(fill_value=0).to_string()); print('rows per site-day', x.groupby(['site_num','date_local']).size().value_counts().sort_index().to_dict()); print('dupe sitepocday',x.groupby(['site_num','poc','date_local']).size().value_counts().sort_index().to_dict());
