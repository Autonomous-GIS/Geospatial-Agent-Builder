import pandas as pd, os
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/pm25_daily.csv'); w=x[(x.state_fips==53)&(x.date_local.str.startswith('2024'))]
for dur in ['24 HOUR','24-HR BLK AVG','1 HOUR']:
 t=w[w.sample_duration==dur]
 print('\n',dur)
 print(t.groupby(['county_fips','site_num','poc']).agg(n=('pm25_daily_mean','size'),date_min=('date_local','min'),date_max=('date_local','max'),max=('pm25_daily_mean','max'),mean=('pm25_daily_mean','mean')).to_string())