import pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 x=pd.read_csv(os.path.join(p,f))
 print('\n',f,x.shape, x.columns.tolist())
 print(x.head(3).to_string(index=False))
 print(x.dtypes.to_dict())