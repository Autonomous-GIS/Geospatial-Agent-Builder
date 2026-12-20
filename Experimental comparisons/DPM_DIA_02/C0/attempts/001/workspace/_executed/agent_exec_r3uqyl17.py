import os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p))
df=pd.read_csv(p)
print(df.shape)
print(df.dtypes)
print(df.head(8).to_string(index=False))
print(df.isna().sum().to_string())