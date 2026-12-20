import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'acs_fl.csv')
df=pd.read_csv(p,nrows=5); print(df.columns.tolist()); print(df.head().to_string()); print(os.path.getsize(p))