import os,pandas as pd,json
b=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(b,f)); print('\n',f,d.shape,d.dtypes.to_dict()); print(d.head(8).to_string(index=False))
with open(os.path.join(b,'counties.geojson')) as fp: g=json.load(fp)
print('\ngeo features',len(g['features'])); print(g['features'][0].keys(),g['features'][0]['properties'])