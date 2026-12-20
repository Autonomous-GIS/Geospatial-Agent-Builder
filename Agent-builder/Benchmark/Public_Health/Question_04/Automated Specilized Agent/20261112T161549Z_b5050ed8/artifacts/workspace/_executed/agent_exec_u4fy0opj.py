import pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f); df=pd.read_csv(p)
 print('\n',f,df.shape,df.columns.tolist())
 print(df.head(6).to_string(index=False))
 print(df.dtypes.to_string())