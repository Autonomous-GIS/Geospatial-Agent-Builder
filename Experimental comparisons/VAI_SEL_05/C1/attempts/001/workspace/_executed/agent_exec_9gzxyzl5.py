import os,json,pandas as pd
from pathlib import Path
from shapely.geometry import shape,Point
base=Path(os.environ['AGENT_DATA_DIR']); props={f['properties']['GEOID']:f for f in json.loads((base/'counties.geojson').read_text())['features'] if f['properties']['GEOID'] in ('48201','48453')}
d=pd.read_csv(base/'pm25_daily.csv'); d=d[(d.state_fips==48)&d.county_fips.isin([201,453])&(pd.to_datetime(d.date_local).dt.year==2024)]
for c,geo in [(201,'48201'),(453,'48453')]:
 z=d[d.county_fips==c][['site_num','latitude','longitude']].drop_duplicates()
 poly=shape(props[geo]['geometry'])
 print(c,props[geo]['properties']['NAME'],'sites',len(z),'all coords in polygon',all(poly.covers(Point(lon,lat)) for _,lat,lon in z.itertuples(index=False,name=None)))
