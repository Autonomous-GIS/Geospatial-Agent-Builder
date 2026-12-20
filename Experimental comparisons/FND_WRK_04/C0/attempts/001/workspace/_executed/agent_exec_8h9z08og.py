import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f)
print(df.shape,df.dtypes.to_dict())
print(df['units'].value_counts(dropna=False).to_string())
print(df['sample_duration'].value_counts(dropna=False).to_string())
print(df['date_local'].min(),df['date_local'].max())
print(df.groupby('state_fips').agg(rows=('pm25_daily_mean','size'),county=('county_fips','nunique'),sites=('site_num',lambda x: None)) if False else '')
# state summary
print(df.groupby('state_fips').agg(n=('pm25_daily_mean','size'),counties=('county_fips','nunique'),site_pocs=('poc','nunique'), obsmin=('date_local','min'),obsmax=('date_local','max')).tail(15))
print(df[['state_fips','county_fips','site_num','poc']].drop_duplicates().groupby('state_fips').size().tail(15))
