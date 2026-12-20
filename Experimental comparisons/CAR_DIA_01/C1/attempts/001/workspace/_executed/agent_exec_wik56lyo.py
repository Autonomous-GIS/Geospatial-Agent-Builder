import os, pandas as pd, json
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(os.path.join(p,'hospitals.csv'))
print(df.state.value_counts().head(10))
print('Texas counties hospitals',df[df.state.eq('TX')].county.value_counts().to_dict())
with open(os.path.join(p,'counties.geojson')) as f: j=json.load(f)
print(j.keys(), len(j.get('features',[])))
print(j['features'][0]['properties'])
