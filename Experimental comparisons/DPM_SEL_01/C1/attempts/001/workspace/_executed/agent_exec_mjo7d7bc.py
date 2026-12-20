import os,json,pandas as pd, collections
base=os.environ['AGENT_DATA_DIR']; df=pd.read_csv(os.path.join(base,'hospitals.csv'))
gj=json.load(open(os.path.join(base,'counties.geojson')))
print('crs',gj.get('crs')); print('hospital distinct')
for c in ['name','state','county','county_fips','type','status','trauma','helipad','source']:
 print(c,df[c].nunique(dropna=False),df[c].value_counts(dropna=False).head(12).to_dict())
print('dupe IDs',df.hospital_id.duplicated().sum(), 'unique coords',df[['latitude','longitude']].duplicated().sum())
print('latlon bounds',df.latitude.min(),df.latitude.max(),df.longitude.min(),df.longitude.max())
print('AZ records', (df.state=='AZ').sum(), 'others',df.state.value_counts().head(10).to_dict())
print('counties AZ features')
for x in gj['features']:
 if x['properties'].get('STATEFP')=='04': print(x['properties'])
