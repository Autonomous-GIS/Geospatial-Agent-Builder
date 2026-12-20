import os,pandas as pd
f=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(f,nrows=8)
print(df.to_string(index=False))
print('\ncolumns',list(df.columns))
print('\ndtypes\n',df.dtypes.to_string())