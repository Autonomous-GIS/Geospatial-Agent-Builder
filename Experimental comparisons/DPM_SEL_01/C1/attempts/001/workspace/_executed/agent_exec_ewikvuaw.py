import pandas as pd, os, json
base=os.environ['AGENT_DATA_DIR']
pd.set_option('display.max_columns',None); pd.set_option('display.width',180)
df=pd.read_csv(os.path.join(base,'hospitals.csv'))
print(df.shape, df.columns.tolist()); print(df.head(8).to_string()); print(df.dtypes)
print(df.isna().sum().to_dict())
with open(os.path.join(base,'counties.geojson')) as f: gj=json.load(f)
print(gj.keys(),len(gj['features']))
print(gj['features'][0].keys(), gj['features'][0]['properties'])
print(gj['features'][0]['geometry']['type'])
