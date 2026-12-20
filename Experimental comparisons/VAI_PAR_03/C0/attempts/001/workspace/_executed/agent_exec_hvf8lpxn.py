import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(os.path.join(D,'hospitals.csv'))
print(h.state.value_counts(dropna=False).head(10)); print(h.status.value_counts(dropna=False)); print('PA',len(h[h.state=='PA']), h[h.state=='PA'].status.value_counts(dropna=False));
print('PA Open rows',h[(h.state=='PA')&(h.status=='OPEN')].shape)
print(h[(h.state=='PA')&(h.status=='OPEN')][['name','latitude','longitude','type']].head(10).to_string(index=False))
print('acs Centre',pd.read_csv(os.path.join(D,'acs_pa.csv')).query('county==27')[['GEOID','total_population_est']].shape)