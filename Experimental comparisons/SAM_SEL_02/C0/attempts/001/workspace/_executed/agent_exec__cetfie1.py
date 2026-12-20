import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_pa.csv')
df=pd.read_csv(p,nrows=8)
print(df.columns.tolist()); print(df.to_string(index=False))
