import pandas as pd, json, os
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/hospitals.csv')
print(df.shape, df.columns.tolist())
print(df.head(8).to_string(index=False))
print(df.dtypes)
g=json.load(open(p+'/counties.geojson'))
print('features',len(g['features']), 'props',g['features'][0]['properties'])
