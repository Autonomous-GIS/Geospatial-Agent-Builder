import os, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for p in D.iterdir():
 print('\n',p.name,p.stat().st_size)
 if p.suffix=='.csv':
  df=pd.read_csv(p); print(df.shape, df.columns.tolist()); print(df.head(3).to_string(index=False))
