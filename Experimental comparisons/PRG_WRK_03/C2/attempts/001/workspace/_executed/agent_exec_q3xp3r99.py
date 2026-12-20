import os,pandas as pd,json,pathlib
b=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 p=b/f
 df=pd.read_csv(p,nrows=5)
 print('\n',f,df.shape, list(df.columns)); print(df.to_string(index=False))
 print('dtypes',df.dtypes.astype(str).to_dict())
geo=json.load(open(b/'counties.geojson')); print('\ngeo keys',geo.keys(),'features',len(geo['features'])); print('properties',geo['features'][0]['properties']); print('crs',geo.get('crs'))
