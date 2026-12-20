import pandas as pd,os
f=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x=f[(f.state_fips==12)&f.sample_duration.isin(['24 HOUR','24-HR BLK AVG'])]
print('daily duration row overlap same county/site/date',x.groupby(['county_fips','site_num','date_local']).sample_duration.nunique().value_counts().to_dict())
print(x.groupby(['county_fips','site_num']).sample_duration.value_counts().unstack(fill_value=0).to_string())