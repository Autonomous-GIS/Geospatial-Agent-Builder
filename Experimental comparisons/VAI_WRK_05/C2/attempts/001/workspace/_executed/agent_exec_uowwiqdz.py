import os,pandas as pd
p=os.environ['AGENT_WORKSPACE']+'/results.csv'; d=pd.read_csv(p,dtype={'geoid':str}); t=d[d.record_type=='tract']
for c in ['53033','53053']:
 x=t[t.geoid.str[:5]==c].sort_values('nearest_open_hospital_km',ascending=False)
 print('\n',x[['geoid','name','tract_population_sum_est','nearest_open_hospital_km','nearest_hospital_name','nearest_hospital_county']].head(8).to_string(index=False))
 print('under 10km tracts', (x.nearest_open_hospital_km<=10).sum(),'/',len(x),'above25', (x.nearest_open_hospital_km>25).sum())