import pandas as pd, json, os
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(os.path.join(p,'hospitals.csv'))
print(df.shape); print(df.dtypes.to_string()); print(df.head(8).to_string())
print('\nstatus',df['STATUS'].value_counts(dropna=False).to_dict() if 'STATUS' in df else '')
with open(os.path.join(p,'counties.geojson')) as f: gj=json.load(f)
print('geojson keys',gj.keys(),'features',len(gj['features']))
print(gj['features'][0].keys(),gj['features'][0].get('properties'))