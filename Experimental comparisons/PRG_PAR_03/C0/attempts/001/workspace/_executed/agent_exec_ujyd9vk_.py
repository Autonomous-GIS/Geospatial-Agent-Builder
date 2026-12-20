import json,os,pandas as pd
j=json.load(open(os.environ['AGENT_DATA_DIR']+'/counties.geojson'))
print(j['crs'])
for f in j['features']:
 p=f['properties']
 if p.get('NAME','').lower()=='travis' and p.get('STATEFP')=='48': print(p, f['geometry']['type'])
h=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/hospitals.csv',dtype={'county_fips':str})
s=h[(h.state=='TX')&(h.county.str.lower()=='travis')]
print('recorded rows',len(s));print(s.status.value_counts(dropna=False));print(s[['hospital_id','name','county_fips','latitude','longitude','status']].to_string(index=False))
try:
 import shapely, geopandas
 print('shapely',shapely.__version__,'gpd',geopandas.__version__)
except Exception as e:print(e)