import os,pandas as pd
from pathlib import Path
f=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'facilities_brooklyn.csv',low_memory=False)
x=pd.to_numeric(f.addressnum,errors='coerce')
print(f.addressnum.dtype, f.loc[f.addressnum.notna()&x.isna(),'addressnum'].value_counts().head(25).to_dict(), int((f.addressnum.notna()&x.isna()).sum()))
