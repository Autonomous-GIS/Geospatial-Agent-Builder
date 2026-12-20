import os,pandas as pd
p=os.environ['AGENT_WORKSPACE']+'/miami_access_sensitivity.csv'; d=pd.read_csv(p)
print(d.shape,d.GEOID.nunique(),d.isna().sum().sum(),d[['within_5mi','within_10mi']].dtypes.to_dict(),d.head(2).to_dict('records'))
