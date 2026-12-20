import pandas as pd, os, numpy as np
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv'))
x=x[(x.state==42)&(x.county==27)]
U=x.poverty_universe_est.sum(); B=x.below_poverty_est.sum()
print(B,U,B/U,100*B/U)
r=x.below_poverty_est/x.poverty_universe_est.replace(0,np.nan)
print((r*x.poverty_universe_est).sum()/x.poverty_universe_est.sum(), 'unweighted',r.mean(),'zero-denom', (x.poverty_universe_est==0).sum())