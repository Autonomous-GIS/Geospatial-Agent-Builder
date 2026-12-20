import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')
df=pd.read_csv(p)
print(df.shape,df.columns.tolist())
print(df.head(8).to_string())
print(df.dtypes.to_string())
print(df.isna().sum().to_string())
