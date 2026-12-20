import os,pandas as pd,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p))
df=pd.read_csv(p,nrows=8)
print(df.to_string(index=False)); print('\ncolumns',df.columns.tolist())
print('geojson bytes',os.path.getsize(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
