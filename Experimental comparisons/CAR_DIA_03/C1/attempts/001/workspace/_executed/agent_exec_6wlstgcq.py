import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(p); print(df.shape); print(df.columns.tolist()); print(df.head(5).to_string()); print(df.dtypes.to_string())