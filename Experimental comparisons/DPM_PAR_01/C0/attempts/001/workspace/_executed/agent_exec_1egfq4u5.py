import pandas as pd, os
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f,nrows=8)
print(df.to_string(index=False)); print('\ncols',list(df.columns))
