import pandas as pd,os
D=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); D=D[(D.state_fips==42)&(D.county_fips==3)]; D['date_local']=pd.to_datetime(D.date_local); y=D[D.date_local.dt.year==2024]
print(y.groupby(['site_num','poc','sample_duration']).agg(n=('pm25_daily_mean','size'),days=('date_local','nunique')).to_string())
print(y[y.site_num.isin([8,64,1301,1376])].sort_values(['site_num','date_local','poc','sample_duration']).head(24).to_string(index=False))