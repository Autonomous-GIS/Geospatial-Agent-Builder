import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p)
print(df.shape); print(df.columns.tolist()); print(df.head(8).to_string(index=False)); print(df.dtypes.to_string())