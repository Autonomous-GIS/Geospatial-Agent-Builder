import os,pandas as pd
from pathlib import Path
a=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'acs_pa.csv')
print((a.total_population_est % 1 != 0).sum(),a.total_population_est.sum())
g=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
pa=g[(g.state=='PA')&(g.status=='OPEN')]
print('unique location duplicate coords',pa[['latitude','longitude']].duplicated().sum())
