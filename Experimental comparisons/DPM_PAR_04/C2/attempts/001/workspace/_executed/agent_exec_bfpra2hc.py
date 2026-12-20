import os,pandas as pd,json
from pathlib import Path
from shapely.geometry import shape, Point
root=Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'})
d['date_local']=pd.to_datetime(d.date_local,errors='coerce')
f=json.load(open(root/'counties.geojson')); poly=shape(next(x['geometry'] for x in f['features'] if x['properties']['GEOID']=='48453'))
x=d[(d.date_local.dt.year==2024)].copy(); x['inside']= [poly.covers(Point(lon,lat)) if pd.notna(lon) and pd.notna(lat) and -180<=lon<=180 and -90<=lat<=90 else False for lon,lat in zip(x.longitude,x.latitude)]
print('2024 rows',len(x),'county key',((x.state_fips.str.zfill(2)=='48')&(x.county_fips.str.zfill(3)=='453')).sum(),'geo inside',x.inside.sum(),'both', (x.inside&(x.state_fips.str.zfill(2)=='48')&(x.county_fips.str.zfill(3)=='453')).sum())
print('Inside ids',x[x.inside][['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates().to_string(index=False))
print('fips but outside', x[((x.state_fips.str.zfill(2)=='48')&(x.county_fips.str.zfill(3)=='453'))&~x.inside][['site_num','latitude','longitude']].drop_duplicates().to_string(index=False))
print('inside but another fips', x[x.inside & ~((x.state_fips.str.zfill(2)=='48')&(x.county_fips.str.zfill(3)=='453'))][['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates().to_string(index=False))