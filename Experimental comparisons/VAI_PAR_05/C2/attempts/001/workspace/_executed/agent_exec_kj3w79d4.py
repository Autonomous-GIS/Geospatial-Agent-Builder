import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv');f=h[h.state.eq('FL')]
print('median all/open',f.beds.median(),f.loc[f.status.eq('OPEN'),'beds'].median())
print('mean all/open',f.beds.mean(),f.loc[f.status.eq('OPEN'),'beds'].mean())
