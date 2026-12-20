import os, pathlib, pandas as pd
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
h=pd.read_csv(p/'hospitals.csv')
print('hospital shape',h.shape,'states',h.state.value_counts().head(10).to_dict())
print('types',h.type.value_counts(dropna=False).head(20).to_dict())
print('statuses',h.status.value_counts(dropna=False).to_dict())
print('TX counties',h[h.state.eq('TX')].county.value_counts().head(15).to_dict())
print('TX Travis',h[(h.state.eq('TX'))&(h.county.str.contains('Travis',case=False,na=False))].shape)
print(h[(h.state.eq('TX'))&(h.county.str.contains('Travis',case=False,na=False))][['hospital_id','name','county','latitude','longitude','beds','type','status']].to_string(index=False))
# inputs summary
acs=pd.read_csv(p/'acs_tx.csv',dtype={'GEOID':str})
print('acs',acs.shape,'county matches',acs[acs.GEOID.str.startswith('48453')].shape, acs[acs.GEOID.str.startswith('48453')].total_population_est.sum())
