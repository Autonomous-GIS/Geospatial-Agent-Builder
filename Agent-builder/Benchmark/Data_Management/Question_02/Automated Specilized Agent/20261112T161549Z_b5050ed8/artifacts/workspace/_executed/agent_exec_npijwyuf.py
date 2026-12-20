import os, pandas as pd, hashlib
base=os.environ['AGENT_DATA_DIR']
for fn in sorted(os.listdir(base)):
 p=os.path.join(base,fn)
 print('\nFILE',fn,'bytes',os.path.getsize(p),'sha256',hashlib.sha256(open(p,'rb').read()).hexdigest())
 with open(p,encoding='utf-8-sig',newline='') as f:
  df=pd.read_csv(f,dtype=str)
 print('shape',df.shape,'columns',list(df.columns))
 print(df.head(4).to_string(index=False))
 print('nulls',df.isna().sum().to_dict())