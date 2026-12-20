import pandas as pd, os
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 df=pd.read_csv(os.path.join(p,f)); print('\n',f,df.shape,df.dtypes.to_dict()); print(df.head(4).to_string(index=False)); print(df.tail(3).to_string(index=False))