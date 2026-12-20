import pandas as pd, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=10)
print(df.dtypes.to_string()); print(df.to_string(index=False))
print('columns',pd.read_csv(p,nrows=0).columns.tolist())
