import pandas as pd,os,json
from shapely.geometry import shape,Point
x=pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv'))
x=x[(x.state_fips==12)&x.county_fips.isin([11,86])&(x.date_local.str.startswith('2024'))].drop_duplicates(['county_fips','site_num'])
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
geo={int(f['properties']['COUNTYFP']):shape(f['geometry']) for f in j['features'] if f['properties']['GEOID'] in ('12011','12086')}
for _,r in x.iterrows(): print(r.county_fips,r.site_num,geo[r.county_fips].covers(Point(r.longitude,r.latitude)))