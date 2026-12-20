import os,pathlib,pandas as pd,json
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
p=base/'pm25_daily.csv'
df=pd.read_csv(p,nrows=5)
print(df.dtypes.to_string()); print(df.to_string(index=False))
g=json.load(open(base/'counties.geojson')); print('features',len(g['features'])); print(g['features'][0]['properties']); print('geom',g['features'][0]['geometry']['type'])
