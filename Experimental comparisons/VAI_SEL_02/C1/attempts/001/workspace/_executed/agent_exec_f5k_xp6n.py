import pandas as pd, os
w=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); w=w[w.state_fips==53]
print(w.groupby(['county_fips','site_num','date_local','poc']).sample_duration.apply(lambda x:'|'.join(sorted(set(x)))).value_counts().to_string())
print('Daily negative & high WA:')
print(w.pm25_daily_mean.describe(percentiles=[.001,.01,.05,.5,.95,.99,.999]).to_string())
print('negative',int((w.pm25_daily_mean<0).sum()),'zero',int((w.pm25_daily_mean==0).sum()),'over 35',int((w.pm25_daily_mean>35).sum()),'>100',int((w.pm25_daily_mean>100).sum()))
print('site/year overall raw records',w.groupby(pd.to_datetime(w.date_local).dt.year).size().to_dict())