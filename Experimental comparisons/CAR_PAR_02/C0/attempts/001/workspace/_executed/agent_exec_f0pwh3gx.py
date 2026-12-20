import pandas as pd,os
s=pd.read_csv(os.path.join(os.environ['AGENT_WORKSPACE'],'mapped_site_values.csv'))
print(s[s.longitude.between(-123.10,-121.82)&s.latitude.between(46.85,48.05)][['site_id','latitude','longitude','annual_mean_pm25']].to_string(index=False))