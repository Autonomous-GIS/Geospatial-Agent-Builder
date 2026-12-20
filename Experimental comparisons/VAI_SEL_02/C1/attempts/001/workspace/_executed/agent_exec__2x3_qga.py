import pandas as pd, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\ncolumns',df.columns.tolist()); print('dtypes',df.dtypes.to_dict())