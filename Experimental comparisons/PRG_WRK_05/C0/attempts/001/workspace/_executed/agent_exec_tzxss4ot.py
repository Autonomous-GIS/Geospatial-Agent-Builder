import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(D+'/acs_tx.csv'); h=pd.read_csv(D+'/hospitals.csv')
print('county records tx',a[(a.state==48)&(a.county==453)].shape)
print(a[(a.state==48)&(a.county==453)].head().to_string(index=False))
print('hosp statuses',h.status.value_counts(dropna=False).to_dict()); print('TX hospitals',h[h.state=='TX'].shape); print(h[(h.state=='TX')].groupby('status').size())
for m in ['geopandas','shapely','scipy','pytest']:
 try:
  mod=__import__(m); print(m,getattr(mod,'__version__','yes'))
 except Exception as e: print(m,'NO',e)
