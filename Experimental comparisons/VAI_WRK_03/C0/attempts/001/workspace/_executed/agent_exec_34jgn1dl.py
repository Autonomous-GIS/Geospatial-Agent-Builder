import pandas as pd, os
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f); print('\n',f,os.path.getsize(p))
 if f.endswith('.csv'):
  df=pd.read_csv(p); print(df.shape,df.columns.tolist()); print(df.head(10).to_string(index=False))
