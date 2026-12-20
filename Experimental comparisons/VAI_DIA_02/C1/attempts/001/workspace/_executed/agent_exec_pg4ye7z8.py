import pandas as pd, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
pa=df[df.state_fips.eq(42)].copy(); pa['year']=pd.to_datetime(pa.date_local).dt.year
print('pa',pa.shape,'years',pa.year.value_counts().sort_index().to_dict(),'date range',pa.date_local.min(),pa.date_local.max())
print('units',pa.units.value_counts().to_dict(),'durations',pa.groupby(['year','sample_duration']).size().unstack(fill_value=0).to_string())
print('sites',pa[['county_fips','site_num','latitude','longitude']].drop_duplicates().shape, 'pocs',pa.poc.nunique())
print('year agg',pa.groupby('year').agg(rows=('pm25_daily_mean','size'),mean=('pm25_daily_mean','mean'),median=('pm25_daily_mean','median'),sd=('pm25_daily_mean','std'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max'),mean_n=('observation_count','mean')).to_string())
print('key dupes',pa.duplicated(['state_fips','county_fips','site_num','poc','date_local']).sum())
print('same site-year',pa.groupby(['year','county_fips','site_num']).size().groupby('year').agg(['count','median','min','max']).to_string())
print('poc site counts by year')
print(pa.groupby('year').apply(lambda x:x[['county_fips','site_num','poc']].drop_duplicates().shape[0]))