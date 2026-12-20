import pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'acs_pa.csv'
df=pd.read_csv(p)
print(df.shape)
print(df.columns.tolist())
print(df.head(4).to_string(index=False))
print(df.dtypes.to_string())
import fiona
f=Path(os.environ['AGENT_DATA_DIR'])/'tracts_pa.gpkg'
print('layers',fiona.listlayers(f))