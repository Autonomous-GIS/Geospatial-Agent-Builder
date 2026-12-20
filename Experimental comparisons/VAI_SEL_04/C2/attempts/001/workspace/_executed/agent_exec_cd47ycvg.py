import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\ncolumns',list(df.columns))
print('county schema peek')
