import os,pandas as pd,json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
print(os.path.getsize(p)); df=pd.read_csv(p,nrows=8); print(df.to_string()); print(pd.read_csv(p,nrows=0).columns.tolist())
geo=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print('features',len(geo['features'])); print([(f['properties'],f['geometry']['type']) for f in geo['features'] if 'Travis' in str(f['properties'])][:3])