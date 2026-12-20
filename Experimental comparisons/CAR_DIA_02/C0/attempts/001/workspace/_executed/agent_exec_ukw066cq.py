from pathlib import Path
import pandas as pd, os
W=Path(os.environ['AGENT_WORKSPACE'])
df=pd.read_csv(W/'tract_road_values.csv',dtype=str)
print(df.head(3).to_string(index=False)); print('rows',len(df),'all geoid length',df.tract_geoid.str.len().value_counts().to_dict())
