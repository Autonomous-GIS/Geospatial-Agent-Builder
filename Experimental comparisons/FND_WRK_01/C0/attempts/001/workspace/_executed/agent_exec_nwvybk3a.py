import pandas as pd, json, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,nrows=5)
print(df.to_string())
print('\ncolumns',pd.read_csv(p,nrows=0).columns.tolist())
g=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print('geo keys',g.keys(),'n',len(g['features']))
print('properties',g['features'][0]['properties'])