import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape,df.columns.tolist()); print(df.head(10).to_string(index=False)); print(df.dtypes)
print(df.describe(include='all').to_string())