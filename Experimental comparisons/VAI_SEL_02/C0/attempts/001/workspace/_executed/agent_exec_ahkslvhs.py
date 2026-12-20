import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
wa=df[df.state_fips=='53'].copy(); wa['year']=pd.to_datetime(wa.date_local).dt.year
print(wa.shape)
print(wa.groupby(['year','sample_duration']).agg(n=('pm25_daily_mean','size'),sites=('site_num','nunique'),mean=('pm25_daily_mean','mean'),med=('pm25_daily_mean','median'),min=('pm25_daily_mean','min'),max=('pm25_daily_mean','max')).to_string())
print('site counts',wa.groupby('year').site_num.nunique().to_dict())
print('duplicate site-poc-day',wa.duplicated(['site_num','poc','date_local']).sum())
print(wa.groupby(['site_num','year']).agg(n=('pm25_daily_mean','size'),poc=('poc','nunique'), county=('county_fips','first'),durations=('sample_duration',lambda x:','.join(sorted(set(x))))).to_string())