import pandas as pd, pathlib, os
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
df=pd.read_csv(p,nrows=8,dtype=str); print(df.to_string(index=False)); print('\ncols',list(df.columns))
