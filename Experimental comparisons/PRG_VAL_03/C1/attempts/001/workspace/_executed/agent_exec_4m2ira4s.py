import os, pandas as pd, json
p=os.environ['AGENT_DATA_DIR']
for f in os.listdir(p):
 print(f, os.path.getsize(os.path.join(p,f)))
print(pd.read_csv(os.path.join(p,'hospitals.csv'), nrows=5).to_string())
with open(os.path.join(p,'counties.geojson')) as f: x=json.load(f)
print(x.keys(), len(x.get('features',[])))
print(x['features'][0].keys()); print(x['features'][0]['properties'])