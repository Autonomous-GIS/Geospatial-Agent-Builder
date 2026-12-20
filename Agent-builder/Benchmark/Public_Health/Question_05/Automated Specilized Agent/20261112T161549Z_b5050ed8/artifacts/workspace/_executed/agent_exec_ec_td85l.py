import pandas as pd, os, numpy as np
b=os.environ['AGENT_DATA_DIR']; p=pd.read_csv(os.path.join(b,'places_nyc_tracts.csv'),dtype={'tractfips':str}); s=pd.read_csv(os.path.join(b,'svi_nyc_tracts.csv'),dtype={'FIPS':str})
a=p.merge(s,left_on='tractfips',right_on='FIPS',how='outer',indicator=True)
print(a._merge.value_counts().to_dict())
print('matched counties',a[a._merge=='both'].countyname.value_counts().to_dict())
print('unmatched places',a[a._merge=='left_only'][['tractfips','countyname','totalpopulation','casthma_crudeprev']].head(30).to_string(index=False))
print('unmatched svi',a[a._merge=='right_only'][['FIPS','STCNTY','RPL_THEMES']].head(20).to_string(index=False))
print('join diff pop places',p.totalpopulation.sum(), 'adult',p.totalpop18plus.sum())
