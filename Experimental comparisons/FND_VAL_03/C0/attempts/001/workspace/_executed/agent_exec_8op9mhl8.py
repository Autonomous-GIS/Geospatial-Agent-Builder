import pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR']
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(os.path.join(p,f)); print('\n',f,d.shape, list(d.columns)); print(d.head(3).to_string(index=False))
g=json.load(open(os.path.join(p,'counties.geojson')));print('geo features',len(g['features']));print(g['features'][0].keys(),g['features'][0]['properties'])