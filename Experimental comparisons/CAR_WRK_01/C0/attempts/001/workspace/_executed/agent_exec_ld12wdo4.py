# summary shares and poverty value quantiles
import numpy as np, pandas as pd, os
p=os.environ['AGENT_DATA_DIR']; ac=pd.read_csv(p+'/acs_pa.csv'); ac=ac[ac.county==27]; r=ac.below_poverty_est/ac.poverty_universe_est.replace(0,np.nan); print(np.nanquantile(r,[0,.2,.4,.6,.8,1]))