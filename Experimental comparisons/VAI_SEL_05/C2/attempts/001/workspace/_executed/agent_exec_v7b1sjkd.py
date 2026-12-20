import json, os
from shapely.geometry import shape, Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); geo=json.load(open(p)); polys={f['properties']['GEOID']:shape(f['geometry']) for f in geo['features'] if f['properties']['GEOID'] in ('48201','48453')}; print(polys.keys())
import pandas as pd
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')); x=x[(x.state_fips==48)&x.county_fips.isin([201,453])]
for c,g in x.groupby('county_fips'):
 sites=g[['site_num','latitude','longitude']].drop_duplicates()
 geo_id=f'48{c:03}'
 tests=[polys[geo_id].covers(Point(r.longitude,r.latitude)) for r in sites.itertuples()]
 print(c,len(sites),sum(tests),[(r.site_num,round(r.latitude,4),round(r.longitude,4),t) for r,t in zip(sites.itertuples(),tests)])