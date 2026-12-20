import pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(p+'/hospitals.csv')
print(h.shape, h.columns.tolist()); print(h.head(8).to_string())
with open(p+'/counties.geojson') as f: g=json.load(f)
print('features',len(g['features']), 'collection crs',g.get('crs'))
print(g['features'][0].keys(), g['features'][0]['properties'])