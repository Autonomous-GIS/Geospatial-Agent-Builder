import os,pandas as pd,numpy as np
D=os.environ['AGENT_DATA_DIR']; p=os.path.join(D,'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape,df.date_local.min(),df.date_local.max(),df.state_fips.value_counts().head(15).to_dict())
fl=df[df.state_fips.eq(12)].copy();print('FL',fl.shape,'dates',fl.date_local.min(),fl.date_local.max(),'counties',fl.county_fips.nunique(),'sites',fl[['county_fips','site_num','poc','latitude','longitude']].drop_duplicates().shape[0])
print('units',fl.units.value_counts().to_dict(),'dur',fl.sample_duration.value_counts().to_dict())
print('obs stats',fl.observation_count.describe(percentiles=[.5,.9,.99]).to_dict())
print('PM',fl.pm25_daily_mean.describe(percentiles=[.5,.9,.99]).to_dict(),'missing',fl.pm25_daily_mean.isna().sum())
print('county sites',fl.groupby('county_fips').agg(records=('pm25_daily_mean','size'),sites=('site_num','nunique'),first=('date_local','min'),last=('date_local','max')).to_string())
