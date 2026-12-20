import pandas as pd, os
from pathlib import Path
f=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv')
f=f[f.state_fips.eq(12)].copy(); f['year']=pd.to_datetime(f.date_local).dt.year
print(pd.crosstab([f.year,f.sample_duration],columns='rows'))
print('\nunique monitor counts per duration and year')
print(f.groupby(['year','sample_duration']).apply(lambda x:x[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape[0],include_groups=False))
print('\nexample duplicated date monitor duration records:')
print(f[f.duplicated(['state_fips','county_fips','site_num','poc','date_local'],keep=False)].sort_values(['site_num','poc','date_local']).head(15).to_string(index=False))
print('\nvalue stats by duration')
print(f.groupby(['year','sample_duration']).pm25_daily_mean.agg(['count','mean','median','min','max']).to_string())
print('\nsite IDs duration changes count', f.groupby(['state_fips','county_fips','site_num','poc']).sample_duration.nunique().value_counts().to_dict())
