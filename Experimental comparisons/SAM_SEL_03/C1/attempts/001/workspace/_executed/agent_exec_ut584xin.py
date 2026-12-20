import pandas as pd,os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print(h.columns.tolist());print(h.dtypes.astype(str).to_dict());print(h.head(4).drop(columns=[c for c in h if c.lower() in ['geometry']]).to_dict('records'));