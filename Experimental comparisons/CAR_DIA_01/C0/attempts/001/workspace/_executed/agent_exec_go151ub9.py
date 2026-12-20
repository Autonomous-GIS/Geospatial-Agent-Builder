import pandas as pd, json, os
p=os.environ['AGENT_DATA_DIR']
df=pd.read_csv(p+'/hospitals.csv')
print(df.shape,df.columns.tolist()); print(df.head(8).to_string()); print(df.dtypes.to_string()); print(df.isna().sum().to_dict())
g=json.load(open(p+'/counties.geojson')); print('geo',len(g.get('features',[])),g.get('features',[{}])[0].get('properties'))