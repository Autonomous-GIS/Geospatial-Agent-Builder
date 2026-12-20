import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
print(df.shape); print(df.dtypes); print(df.nunique()); print(df['state_fips'].value_counts(dropna=False).to_dict()); print(df['date_local'].min(),df['date_local'].max()); print(df['units'].value_counts(dropna=False)); print(df['sample_duration'].value_counts(dropna=False)); print(df.isna().sum().to_dict())