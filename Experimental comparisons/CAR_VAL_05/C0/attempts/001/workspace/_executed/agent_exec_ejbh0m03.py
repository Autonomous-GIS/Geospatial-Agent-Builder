import pandas as pd, os, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=5)
print(df.columns.tolist()); print(df.to_string(index=False))
g=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print(g.keys(),len(g['features']))
print(g['features'][0].keys(),g['features'][0]['properties'])