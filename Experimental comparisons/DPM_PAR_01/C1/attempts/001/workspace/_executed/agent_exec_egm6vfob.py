import os,pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\ncolumns',df.columns.tolist())
# chunks basic
x=pd.read_csv(p)
print('shape',x.shape); print(x.dtypes.to_string()); print(x.isna().sum().to_string())