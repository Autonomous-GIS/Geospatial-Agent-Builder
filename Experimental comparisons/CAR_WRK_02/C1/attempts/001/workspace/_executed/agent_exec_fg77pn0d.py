import pandas as pd, os
from pathlib import Path
f=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(f,nrows=8); print(df.to_string()); print(pd.read_csv(f,nrows=0).columns.tolist())
