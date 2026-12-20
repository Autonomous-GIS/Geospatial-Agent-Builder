import os,pandas as pd
from pathlib import Path
f=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',low_memory=False)
print('geometry missing',f.geometry.isna().sum())
print(f.loc[f.geometry.isna(),['uid','facname','latitude','longitude','xcoord','ycoord','nta2020']].head(20).to_string(index=False))
