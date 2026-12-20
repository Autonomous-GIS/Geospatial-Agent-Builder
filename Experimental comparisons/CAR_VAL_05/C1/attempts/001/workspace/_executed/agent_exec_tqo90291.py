import pandas as pd, pathlib, os, json
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); m=pd.read_csv(w/'map_data.csv')
print('sites',len(m),'counties',m.county_fips5.nunique(),'days range',m.valid_days.min(),m.valid_days.max(),'mean range',m.pm25_2024_mean.min(),m.pm25_2024_mean.max(),'poc range',m.pocs.min(),m.pocs.max())
print('summaries',m[['site_id','county_name','pm25_2024_mean','valid_days']].sort_values('pm25_2024_mean').head(3).to_string(index=False), '\n',m[['site_id','county_name','pm25_2024_mean','valid_days']].sort_values('pm25_2024_mean').tail(3).to_string(index=False))
print('files',[(x.name,x.stat().st_size) for x in [w/'map.png',w/'map_data.csv',w/'analysis.py']])