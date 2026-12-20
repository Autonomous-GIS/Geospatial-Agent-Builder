import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); d=pd.read_csv(p)
d['date']=pd.to_datetime(d.date_local, errors='coerce'); d['year']=d.date.dt.year
print('years',d.year.value_counts(dropna=False).sort_index().to_dict())
print('state counts',d.groupby('state_fips').size().sort_values(ascending=False).head(20).to_dict())
pa=d[d.state_fips==42].copy()
print('PA shape',pa.shape, 'years',pa.year.value_counts().sort_index().to_dict())
print('county',pa.county_fips.nunique(),'site triples',pa[['county_fips','site_num']].drop_duplicates().shape[0], 'POCs',pa.poc.nunique())
print('units',pa.units.value_counts().to_dict()); print('duration',pa.sample_duration.value_counts().to_dict())
print('date range',pa.date.min(),pa.date.max())
print('missing',pa.isna().sum().to_dict())
print('PA first rows',pa.head(3).to_string(index=False))