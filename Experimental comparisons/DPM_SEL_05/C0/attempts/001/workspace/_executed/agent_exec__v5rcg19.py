import os,pandas as pd,json
from shapely.geometry import shape,Point
D=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(D+'/pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str}); d['year']=pd.to_datetime(d.date_local).dt.year
pa=d[(d.state_fips=='42')&(d.year==2024)]
geo=json.load(open(D+'/counties.geojson')); fs=[f for f in geo['features'] if f['properties']['STATEFP']=='42']; polys=[(f['properties']['GEOID'],f['properties']['NAME'],shape(f['geometry'])) for f in fs]
print('PA polys',len(fs),'GEOID set', sorted(f['properties']['GEOID'] for f in fs))
site=pa.groupby(['state_fips','county_fips','site_num']).agg(rows=('date_local','size'),pocs=('poc',lambda x:','.join(sorted(set(x)))),lat=('latitude','first'),lon=('longitude','first'), coords=('latitude','nunique')).reset_index()
for _,r in site.iterrows():
 pt=Point(r.lon,r.lat); containing=[(g,n) for g,n,p in polys if p.covers(pt)]
 print(r.county_fips,r.site_num,'rows',r.rows,'poc',r.pocs,'coordvar',r.coords,'point county',containing,'claimed', '42'+r.county_fips)
