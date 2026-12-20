import pandas as pd,os
from pathlib import Path
t=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'acs_az.csv',dtype={'GEOID':'string'})
print(t.dtypes.to_dict()); print(t[['state','county']].drop_duplicates().head(12).to_string(index=False))