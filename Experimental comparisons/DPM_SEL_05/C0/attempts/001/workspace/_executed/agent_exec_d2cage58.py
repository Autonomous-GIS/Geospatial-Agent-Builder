import os,pandas as pd,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p)
print(df.shape, df.columns.tolist())
print(df.dtypes.to_string())
print(df.head(10).to_string(index=False))
print('\nnulls',df.isna().sum().to_dict())
print('\ngeo',open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')).read(700))