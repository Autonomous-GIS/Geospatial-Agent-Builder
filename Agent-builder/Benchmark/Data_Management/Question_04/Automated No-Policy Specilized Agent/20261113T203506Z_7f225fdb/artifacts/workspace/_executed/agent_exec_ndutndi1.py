import pandas as pd, os
base=os.environ['AGENT_DATA_DIR']
for f in os.listdir(base):
 p=os.path.join(base,f); df=pd.read_csv(p)
 print('\nFILE',f, 'shape',df.shape,'cols',list(df.columns))
 print(df.head(8).to_string(index=False))