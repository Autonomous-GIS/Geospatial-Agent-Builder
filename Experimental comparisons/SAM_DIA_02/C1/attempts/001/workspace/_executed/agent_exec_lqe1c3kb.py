import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=10)
print(df.to_string(index=False)); print('\ncolumns',df.columns.tolist())
print(pd.read_csv(p,nrows=0).dtypes)
