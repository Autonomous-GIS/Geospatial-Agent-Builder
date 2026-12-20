import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=8); print(df.to_string()); print(pd.read_csv(p,nrows=0).columns.tolist())
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: g=json.load(f)
print(g.keys(),len(g.get('features',[]))); print(g['features'][0].get('properties'))