import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=5); print(df.to_string()); print(df.dtypes)
g=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); j=json.load(open(g)); print(j.keys(),len(j['features'])); print(j['features'][0]['properties']); print(j['features'][0]['geometry']['type'])