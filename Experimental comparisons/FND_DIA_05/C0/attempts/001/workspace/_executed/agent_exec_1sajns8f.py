import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape)
print(df.date_local.min(),df.date_local.max(),df.state_fips.nunique(),df.state_fips.value_counts().head(10).to_dict())
wa=df[df.state_fips==53]
print('WA',wa.shape,wa.date_local.min(),wa.date_local.max(),wa.county_fips.nunique(),wa.sample_duration.value_counts().to_dict(),wa.units.value_counts().to_dict())
print(wa.groupby('county_fips').agg(rows=('pm25_daily_mean','size'),sites=('site_num','nunique'),days=('date_local','nunique'),minval=('pm25_daily_mean','min'),maxval=('pm25_daily_mean','max')).sort_values('rows',ascending=False).to_string())