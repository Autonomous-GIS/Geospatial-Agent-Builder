import pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f)
 df=pd.read_csv(p)
 print('\nFILE',f,'shape',df.shape)
 print(df.dtypes.to_string())
 print(df.head(3).to_string(index=False))