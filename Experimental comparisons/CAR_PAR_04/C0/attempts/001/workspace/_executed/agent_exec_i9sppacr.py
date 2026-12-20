import pandas as pd, json, os
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/hospitals.csv')
print(df.shape); print(df.columns.tolist()); print(df.head(8).to_string())
g=json.load(open(p+'/counties.geojson')); print('features',len(g['features'])); print(g['features'][0].keys()); print(g['features'][0]['properties'])