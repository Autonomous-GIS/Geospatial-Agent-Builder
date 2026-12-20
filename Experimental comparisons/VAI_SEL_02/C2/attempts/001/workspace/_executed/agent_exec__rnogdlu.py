import os, pandas as pd, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('columns',list(df.columns)); print('dtypes',df.dtypes.astype(str).to_dict())
print('bytes',p.stat().st_size)
