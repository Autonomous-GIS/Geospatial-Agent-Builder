import os,pandas as pd
x=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv')
for m in x.metric:
 if any(z in m for z in ['within_10km','10km_buffers','10km_site','within_20km','20km_buffers','20km_site','latitude','longitude']):
  print(m,x.loc[x.metric==m,['value','unit','geography']].iloc[0].to_dict())