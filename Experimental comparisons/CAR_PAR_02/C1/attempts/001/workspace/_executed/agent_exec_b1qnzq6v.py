import pandas as pd, os
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
x['date_local']=pd.to_datetime(x.date_local,errors='coerce')
x=x[(x.state_fips==53)&(x.date_local.dt.year==2024)].copy()
keys=['county_fips','site_num']
daily=x.groupby(keys+['date_local'],as_index=False).agg(daily_site_value=('pm25_daily_mean','mean'))
site=daily.groupby(keys).agg(mean=('daily_site_value','mean'),median=('daily_site_value','median'),min=('daily_site_value','min'),max=('daily_site_value','max'),days=('daily_site_value','size')).reset_index()
print(site[['mean','median','min','max','days']].describe().to_string())
print(site.sort_values('mean').to_string(index=False))
