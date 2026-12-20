import os, pathlib, pandas as pd, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 df=pd.read_csv(D/f)
 print('\n',f, df.shape, df.dtypes.to_dict())
 print(df.head(5).to_string(index=False))
 print('nulls',df.isna().sum().to_dict())
 print('unique counts', {c:df[c].nunique(dropna=False) for c in df.columns})
p=json.loads((D/'counties.geojson').read_text())
print('\ngeo features',len(p['features']))
print('properties first',p['features'][0]['properties'])
print('geometry type',p['features'][0]['geometry']['type'])
