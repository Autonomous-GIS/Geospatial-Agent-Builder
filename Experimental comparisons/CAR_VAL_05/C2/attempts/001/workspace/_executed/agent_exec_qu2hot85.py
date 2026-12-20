import pandas as pd,json,pathlib,os,math
try:
 import shapely; from shapely.geometry import shape,Point
 print('shapely',shapely.__version__)
except Exception as e: print('shapely error',repr(e))
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(p/'pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
df['date_local']=pd.to_datetime(df.date_local,errors='coerce')
# normalize numeric FIPS widths (state 2, county 3); input as str still likely 42 / 1 etc
for c,w in [('state_fips',2),('county_fips',3),('site_num',4),('poc',2)]: df[c]=df[c].str.zfill(w)
pa=df[(df.state_fips=='42')&(df.date_local.dt.year==2024)].copy()
valid=pa[pa.sample_duration.isin(['24-HR BLK AVG','24 HOUR'])].copy()
key=['state_fips','county_fips','site_num']
# site day aggregation
sd=valid.groupby(key+['date_local'],as_index=False).agg(pm25_site_day=('pm25_daily_mean','mean'),poc_count=('poc','nunique'),daily_rows=('poc','size'))
site=sd.groupby(key,as_index=False).agg(pm25_2024_mean=('pm25_site_day','mean'),site_days=('date_local','nunique'),first_day=('date_local','min'),last_day=('date_local','max'),max_channels_day=('poc_count','max'),n_rows=('daily_rows','sum'))
site['coverage_pct']=site.site_days/366*100
print('eligible rows',len(valid),'sites',len(site),'site-days',len(sd),'site-day multi row',sum(sd.daily_rows>1),'site-day multichannel',sum(sd.poc_count>1))
print('support quantiles',site.site_days.describe(percentiles=[.1,.25,.5,.75,.9]).to_string())
print('sites < 30 days',sum(site.site_days<30),'min max',site.site_days.min(),site.site_days.max())
print('per site:',site[['county_fips','site_num','site_days','pm25_2024_mean']].sort_values(['county_fips','site_num']).to_string(index=False))
print('coords variation all rows site',pa.groupby(key).agg(lat=('latitude','nunique'),lon=('longitude','nunique')).query('lat>1 or lon>1').shape[0])
print('qual site matches source unique',pa[key].drop_duplicates().shape[0], 'qual 50 keys',pa[key].drop_duplicates().merge(site[key],on=key).shape[0])
# geojson matches
geo=json.loads((p/'counties.geojson').read_text())
features=geo['features']; pa_counties={f['properties']['GEOID']:shape(f['geometry']) for f in features if f['properties']['STATEFP']=='42'}
print('PA polygons',len(pa_counties))
# each site coord; boundary-sensitive covers
meta=pa.groupby(key,as_index=False).agg(latitude=('latitude','first'),longitude=('longitude','first'))
ass=[]
for r in meta.itertuples(index=False):
 point=Point(r.longitude,r.latitude)
 inside=[g for g,poly in pa_counties.items() if poly.covers(point)]
 ass.append((r.state_fips,r.county_fips,r.site_num,inside))
mis=[a for a in ass if not a[3] or (a[0]+a[1] not in a[3])]
print('site geography no/mismatch',len(mis),mis[:15])
print('site overlap coordinates')
print(meta.groupby(['latitude','longitude']).size().value_counts().sort_index().to_dict())
print(meta.groupby(['latitude','longitude']).filter(lambda z:len(z)>1)[key+['latitude','longitude']].to_string(index=False))
