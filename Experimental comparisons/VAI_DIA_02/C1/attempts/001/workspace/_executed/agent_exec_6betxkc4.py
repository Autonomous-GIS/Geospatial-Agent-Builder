import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape)
print(df.dtypes)
print(df.head(8).to_string(index=False))
print(df.describe(include='all').to_string())