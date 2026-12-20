import os,pandas as pd
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 df=pd.read_csv(p)
 print('\nFILE',f,'shape',df.shape,'columns',list(df.columns))
 print(df.head(8).to_string(index=False))
 print(df.dtypes.to_string())