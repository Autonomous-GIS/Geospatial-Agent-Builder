import os,pandas as pd,json,pathlib,collections
p=pathlib.Path(os.environ['AGENT_DATA_DIR']); df=pd.read_csv(p/'hospitals.csv')
az=df[df.state.eq('AZ')]
print('AZ count',len(az)); print('AZ county names/fips',az.groupby(['county','county_fips']).size().to_string())
print('AZ fields names',az.name.value_counts().to_dict(),'sources',az.source.value_counts().to_dict())
print('AZ coords minmax',az[['latitude','longitude']].agg(['min','max']).to_dict())
print('az status-type',az.groupby(['status','type']).size().to_string())
print('bad coords rows',az[(~az.longitude.between(-180,180))|(~az.latitude.between(-90,90))].to_dict('records'))
print('az exact coord duplicate',az[az.duplicated(['latitude','longitude'],False)].to_string(index=False))
with open(p/'counties.geojson') as f: gj=json.load(f)
props=[f['properties'] for f in gj['features'] if f['properties']['STATEFP']=='04']
print('AZ county polygons',len(props));print([(x['GEOID'],x['NAME']) for x in props])
