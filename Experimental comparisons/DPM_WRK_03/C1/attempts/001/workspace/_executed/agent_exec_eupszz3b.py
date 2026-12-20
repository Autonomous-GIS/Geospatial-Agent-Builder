import pandas as pd, json
from pathlib import Path
root=Path('/tmp/gis_run_hayxiu0j/input')
df=pd.read_csv(root/'hospitals.csv')
print(df.shape); print(df.columns.tolist()); print(df.dtypes.to_string()); print(df.head(3).to_string())
