import os, pandas as pd, json
D=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 p=os.path.join(D,f); df=pd.read_csv(p)
 print('\n',f,df.shape,df.columns.tolist()); print(df.head().to_string(index=False)); print(df.dtypes.to_dict())
p=os.path.join(D,'counties.geojson')
with open(p) as f: gj=json.load(f)
print('\ngeojson',gj.keys(),len(gj['features']))
for feat in gj['features'][:3]: print(feat['properties'],feat['geometry']['type'])