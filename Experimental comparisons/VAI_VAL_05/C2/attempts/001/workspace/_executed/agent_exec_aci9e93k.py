import os,pandas as pd
x=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv')
print(x[x.metric.str.contains('site_daily|site_2024_mean|monitor_site_lat|monitor_site_long')][['metric','value','geography']].to_string(index=False))
print('\n10km bounds')
print(x[x.metric.str.contains('10km')][['metric','value','unit']].to_string(index=False))