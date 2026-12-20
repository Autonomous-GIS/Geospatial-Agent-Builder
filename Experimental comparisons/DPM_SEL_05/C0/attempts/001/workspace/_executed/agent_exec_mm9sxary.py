import os,pandas as pd,json,collections
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
d['year']=pd.to_datetime(d.date_local).dt.year
print('states',d.groupby('state_fips').size().to_dict(),'years',d.year.value_counts().sort_index().to_dict())
pa=d[(d.state_fips=='42')&(d.year==2024)].copy()
print('PA24 rows',len(pa),'sites key',pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'coords',pa[['latitude','longitude']].drop_duplicates().shape[0])
print('county codes',pa.county_fips.value_counts().to_dict())
print('sample',pa.head().to_string(index=False))
print('Fips combo site count',pa.groupby(['county_fips','site_num']).size().to_string())
print('site coordinate variation')
print(pa.groupby(['county_fips','site_num']).agg(n=('poc','size'),pocs=('poc','nunique'),lat_n=('latitude','nunique'),lon_n=('longitude','nunique'),days=('date_local','nunique'),minlat=('latitude','min'),maxlat=('latitude','max'),minlon=('longitude','min'),maxlon=('longitude','max')).to_string())
geo=json.load(open(D+'/counties.geojson'))
print('features',len(geo['features']),collections.Counter(f['properties']['STATEFP'] for f in geo['features']))
print('PA counties',[(f['properties']['GEOID'],f['properties']['NAME']) for f in geo['features'] if f['properties']['STATEFP']=='42'])