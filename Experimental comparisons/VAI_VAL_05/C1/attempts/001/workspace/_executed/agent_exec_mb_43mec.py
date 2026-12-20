import os,pandas as pd
p=os.path.join(os.environ['AGENT_WORKSPACE'],'results.csv'); d=pd.read_csv(p)
print(d[d.record_type=='summary'][['metric','value','unit']].to_string(index=False))
print('\nSites rows')
print(d[d.record_type=='site'][['tract_geoid','site_num','metric','value','unit']].to_string(index=False))
