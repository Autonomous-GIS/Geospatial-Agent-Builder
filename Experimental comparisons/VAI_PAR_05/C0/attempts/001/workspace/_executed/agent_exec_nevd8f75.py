import os,pandas as pd,json
p=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(p,f)); print('\n',f,d.shape,d.columns.tolist()); print(d.head(8).to_string(index=False)); print(d.dtypes)
with open(os.path.join(p,'counties.geojson')) as f: g=json.load(f)
print('geo',len(g['features']), g['features'][0].keys(),g['features'][0]['properties'])