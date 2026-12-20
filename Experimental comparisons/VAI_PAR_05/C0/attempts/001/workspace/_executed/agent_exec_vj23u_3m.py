import pandas as pd, numpy as np, os
p=os.environ['AGENT_DATA_DIR']; h=pd.read_csv(p+'/hospitals.csv'); fl=h[h.state.eq('FL')].copy()
print(fl[fl.beds.isna()].groupby(['type','status']).size())
print(fl.groupby('county_fips').size().describe())
print('beds zero', (fl.beds==0).sum(), 'types medians',fl.groupby('type').beds.median().to_dict())