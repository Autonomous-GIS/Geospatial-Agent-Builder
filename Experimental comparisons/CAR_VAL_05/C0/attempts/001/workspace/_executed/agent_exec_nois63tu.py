import pandas as pd, os, json, collections
from shapely.geometry import shape, Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'); df=pd.read_csv(p)
pa=df[(df.state_fips==42)&df.date_local.str.startswith('2024')].copy()
pa['county_fips']=pa.county_fips.astype(str).str.zfill(3)
pa['site']=pa.county_fips+'-'+pa.site_num.astype(str).str.zfill(4)
print('sample duration across sites')
print(pa.groupby('sample_duration').agg(rows=('date_local','size'),sites=('site','nunique'),pocs=('poc','nunique')).to_string())
print('site/sample counts',pa.groupby(['site','sample_duration']).size().groupby('sample_duration').describe().to_string())
# daily duplicated per unique site/date and POC
print('dupes site date POC',pa.duplicated(['site','date_local','poc']).sum(),'site date',pa.duplicated(['site','date_local']).sum())
print('site point count',pa.groupby('site')[['latitude','longitude']].nunique().max())
# geo features state 42 and point assignment
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
f=[x for x in j['features'] if x['properties']['STATEFP']=='42']
print('PA geom',len(f),[x['properties']['NAME'] for x in f[:4]])
polys={x['properties']['COUNTYFP']:shape(x['geometry']) for x in f}
sites=pa.drop_duplicates('site').copy()
for _,r in sites.iterrows():
 pt=Point(r.longitude,r.latitude)
 matches=[c for c,p in polys.items() if p.covers(pt)]
 if not matches: print('NO MATCH',r.site,r.latitude,r.longitude,r.county_fips)
 elif r.county_fips not in matches: print('MISMATCH',r.site, r.county_fips,matches)
print('unique location sites',len(sites))
# sampled distinctions
print(pa.groupby('site').agg(rows=('date_local','size'),pocs=('poc','nunique'),mean=('pm25_daily_mean','mean'),days=('date_local','nunique')).sort_values('rows').head(12).to_string())
