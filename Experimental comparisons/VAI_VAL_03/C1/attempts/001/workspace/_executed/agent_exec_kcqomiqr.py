import pandas as pd, numpy as np, os
base=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(os.path.join(base,'hospitals.csv'), low_memory=False)
a=pd.read_csv(os.path.join(base,'acs_wa.csv'), dtype={'GEOID':str})
print('hospitals',h.shape,'states',h.state.value_counts(dropna=False).to_dict(),'status',h.status.value_counts(dropna=False).to_dict())
wa=h[h.state.astype(str).str.upper().eq('WA')]
print('WA',wa.shape,'status',wa.status.value_counts(dropna=False).to_dict(),'coords null',wa[['latitude','longitude']].isna().any(axis=1).sum(),'type',wa.type.value_counts().to_dict())
print('acs',a.shape,'king rows',a[(a.state.astype(str).str.zfill(2)=='53')&(a.county.astype(str).str.zfill(3)=='033')].shape)
k=a[(a.state.astype(str).str.zfill(2)=='53')&(a.county.astype(str).str.zfill(3)=='033')].copy()
k['poverty_rate']=k.below_poverty_est/k.poverty_universe_est
print('king poverty nulls',k.poverty_rate.isna().sum(),'pop sum',k.total_population_est.sum(),'tract median',k.poverty_rate.median(),'count',len(k),'tie',sum(k.poverty_rate==k.poverty_rate.median()))
print('poverty bounds',k.poverty_rate.describe().to_dict(),'pop null',k.total_population_est.isna().sum())
print('hospital WA open coordinates ranges',wa[wa.status.str.upper().eq('OPEN')][['latitude','longitude']].describe().to_string())