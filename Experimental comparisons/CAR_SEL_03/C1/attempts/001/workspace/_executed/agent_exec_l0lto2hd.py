import pandas as pd, os, numpy as np
x=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_az.csv'); v=x[(x.state==4)&(x.county==19)].below_poverty_est
print('zeros', (v==0).sum(),'uniq',v.nunique(),'sum',v.sum()); print(np.quantile(v[v>0],[.25,.5,.75]))