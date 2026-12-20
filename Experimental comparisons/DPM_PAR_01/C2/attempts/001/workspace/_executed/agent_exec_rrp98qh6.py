import os,pandas as pd,json,pathlib
f=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(f, low_memory=False)
print(df.shape)
print(df.dtypes.to_string())
print(df.head(5).to_string(index=False))
print(df.isna().sum().to_string())
print(df.describe(include='all').to_string())