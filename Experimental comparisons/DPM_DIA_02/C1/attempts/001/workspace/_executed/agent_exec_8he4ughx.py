import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape)
print(df.dtypes.to_string())
print(df.head(8).to_string(index=False))
print(df.isna().sum().to_string())