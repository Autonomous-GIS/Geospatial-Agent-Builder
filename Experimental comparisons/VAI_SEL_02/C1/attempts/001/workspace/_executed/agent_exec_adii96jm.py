import pandas as pd, os
w=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); w=w[w.state_fips==53]
print(w.groupby(['county_fips','site_num','date_local']).size().value_counts().sort_index().to_dict())
print('per site POC durations:')
print(w.groupby(['county_fips','site_num','poc','sample_duration']).size().groupby(level=[0,1]).size().value_counts().to_dict())
print(w.groupby(['county_fips','site_num','poc','sample_duration']).size().groupby(level=[0,1,2]).size().value_counts().to_dict())
# sample where distinct POCs records same dates
for date in ['2023-01-01','2023-06-15','2024-01-01']:
 x=w[w.date_local==date]
 print('\n',date,x[['county_fips','site_num','poc','pm25_daily_mean','sample_duration','observation_count']].head(15).to_string(index=False))
# IDs: site counts
print(w.groupby(['county_fips','site_num']).agg(lat=('latitude','first'),lon=('longitude','first'),rows=('date_local','size'),pocs=('poc','nunique')).sort_values('rows').to_string())