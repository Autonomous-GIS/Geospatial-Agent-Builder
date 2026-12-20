import os,pandas as pd, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p))
df=pd.read_csv(p)
print(df.shape,df.dtypes.to_dict());print(df.head(10).to_string(index=False));print(df.tail(3).to_string(index=False));
q=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
print('geo size',os.path.getsize(q))
g=json.load(open(q));print(g.keys(),len(g['features']));print(g['features'][0]['properties'])