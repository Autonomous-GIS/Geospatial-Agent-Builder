import pandas as pd, numpy as np, os, pathlib, json
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p, dtype={'date_local':'string','units':'string','sample_duration':'string'})
print(df.shape)
print(df.isna().sum().to_dict())
print('years',df.date_local.str[:4].value_counts(dropna=False).sort_index().to_dict())
print('states',df.state_fips.value_counts().head(20).to_dict())
print('units',df.units.value_counts(dropna=False).to_dict())
print('duration',df.sample_duration.value_counts(dropna=False).to_dict())
print('obscount',df.observation_count.describe(percentiles=[.01,.5,.9,.99]).to_dict())
print('date minmax',df.date_local.min(),df.date_local.max())
print('county count states 42',df.loc[df.state_fips.eq(42),'county_fips'].nunique())
print('site rows year state',df.assign(year=df.date_local.str[:4]).groupby(['state_fips','year']).size().to_string())
