import os,pandas as pd,json
base=os.environ['AGENT_DATA_DIR']
f=os.path.join(base,'pm25_daily.csv')
print(os.path.getsize(f)); df=pd.read_csv(f,nrows=8); print(df.to_string()); print(pd.read_csv(f,nrows=0).columns.tolist())
g=json.load(open(os.path.join(base,'counties.geojson')))
print('geo',g.keys(),len(g['features']))
print(g['features'][0].keys(),g['features'][0]['properties'])