import os,pandas as pd,geopandas as gpd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); p=pd.read_csv(r/'pm25_daily.csv'); c=gpd.read_file(r/'counties.geojson'); cf=c[c.STATEFP.astype(str).str.zfill(2)=='12']
fl=p[p.state_fips.eq(12)].drop_duplicates(['county_fips','site_num','latitude','longitude'])
pt=gpd.GeoDataFrame(fl,geometry=gpd.points_from_xy(fl.longitude,fl.latitude),crs=4326)
j=gpd.sjoin(pt,cf[['COUNTYFP','NAME','geometry']],how='left',predicate='within')
m=j[j.COUNTYFP.astype(int)!=j.county_fips]
print(m[['county_fips','site_num','latitude','longitude','COUNTYFP','NAME']].to_string(index=False))
print('County mapping code->name in geojson')
print(cf[['COUNTYFP','NAME']].sort_values('COUNTYFP',key=lambda s:s.astype(int)).to_string(index=False))
print('Input metadata files?')
