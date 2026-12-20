import json,os,pandas as pd
from shapely.geometry import shape,Point
geo=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
for feat in geo['features']:
 if feat['properties']['GEOID']=='48453': print(feat['properties'])
# county ids maybe row state count all dataset 2024
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'),parse_dates=['date_local'])
x=x[(x.state_fips==48)&(x.county_fips==453)&(x.date_local.dt.year==2024)]
f=next(f for f in geo['features'] if f['properties']['GEOID']=='48453'); poly=shape(f['geometry'])
print('within',[(int(r.site_num),poly.covers(Point(r.longitude,r.latitude))) for r in x[['site_num','latitude','longitude']].drop_duplicates().itertuples(index=False)])
print('all 2024 rows qualifying records distinct POC etc')
print(x.groupby('site_num').agg(rows=('date_local','size'),dates=('date_local','nunique'),pocs=('poc','nunique'),obs=('observation_count','sum')).to_dict('index'))
print('units',x.units.unique(),'dur',x.sample_duration.unique())