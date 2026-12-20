import pandas as pd, os
c=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'acs_az.csv'),dtype={'GEOID':str})
print(c.shape); print(c.columns.tolist()); print(c.dtypes.to_string()); print(c.head(8).to_string(index=False)); print(c.tail(3).to_string(index=False))