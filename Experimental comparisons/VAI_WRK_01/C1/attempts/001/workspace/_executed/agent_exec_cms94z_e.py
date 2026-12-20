import pandas as pd, os, numpy as np
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(root+'/hospitals.csv'); x=h[(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')]
df=pd.read_csv(ws+'/travis_health_geography.csv',dtype={'GEOID':str})
print('eligible records',len(x),'missing coords',x.latitude.isna().sum()+x.longitude.isna().sum())
print('csv',len(df),'unique IDs',df.GEOID.nunique(),'missing',df.isna().sum().to_dict())
print('monotonic',bool(((df.acute_facility_records_within_5km<=df.acute_facility_records_within_10km)&(df.acute_facility_records_within_10km<=df.acute_facility_records_within_20km)).all()), 'min/max',df.nearest_open_acute_distance_km.min(),df.nearest_open_acute_distance_km.max())
