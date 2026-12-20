import pandas as pd, os, json
from shapely.geometry import shape, Point
p=os.path.join(os.environ['AGENT_DATA_DIR'],'pm25_daily.csv')
df=pd.read_csv(p,parse_dates=['date_local'])
d24=df[df.date_local.dt.year==2024].copy()
print('rows total,2024',len(df),len(d24)); print('2024 years',df.date_local.dt.year.value_counts().sort_index().to_dict())
print('county labels',d24.groupby(['state_fips','county_fips']).size().sort_values(ascending=False).head(20).to_dict())
print('id count',d24[['state_fips','county_fips','site_num','poc']].drop_duplicates().shape, 'sites',d24[['state_fips','county_fips','site_num']].drop_duplicates().shape)
print('coords', d24[['latitude','longitude']].isna().sum().to_dict());
geo=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
f=next(x for x in geo['features'] if x['properties']['GEOID']=='48453'); poly=shape(f['geometry'])
print('poly bounds',poly.bounds)
unique=d24[['state_fips','county_fips','site_num','latitude','longitude']].drop_duplicates()
inside=unique.apply(lambda r: poly.covers(Point(r.longitude,r.latitude)),axis=1)
print('Unique combos inside',sum(inside),'outside',sum(~inside)); print(unique.loc[inside].to_string(index=False));
print('by county attrib location in/out',d24.groupby(['state_fips','county_fips']).size().to_dict())