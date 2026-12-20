import pandas as pd,os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); t=pd.read_csv(D/'acs_az.csv',dtype=str)
print(t[['state','county','GEOID']].head(3).to_string(index=False)); print(t.county.value_counts().head(8)); print(t[t.NAME.str.contains('Pima',case=False)].head().to_string(index=False)); print('state vals',t.state.unique()[:10])
