import os,pandas as pd,json
root=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(root,f))
 print('\n',f,d.shape, d.dtypes.to_dict(), '\n',d.head(4).to_string(index=False))
 print('nulls',d.isna().sum().to_dict())
with open(os.path.join(root,'counties.geojson')) as f: g=json.load(f)
print('\ngeojson',g.keys(),len(g.get('features',[])))
print('properties',g['features'][0]['properties'])
print('geom',g['features'][0]['geometry']['type'])