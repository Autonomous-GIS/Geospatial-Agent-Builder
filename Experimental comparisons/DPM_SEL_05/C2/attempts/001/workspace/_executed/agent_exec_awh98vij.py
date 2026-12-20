import geopandas as gpd, pandas as pd, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
raw=pd.read_csv(p/'pm25_daily.csv',dtype={'state_fips':str,'county_fips':str,'site_num':str,'poc':str})
d=raw[(raw.state_fips=='42') & raw.date_local.str.startswith('2024')]
sitecols=['state_fips','county_fips','site_num','latitude','longitude']
sites=d[sitecols].drop_duplicates().copy(); sites['site_id']=sites.state_fips+'-'+sites.county_fips+'-'+sites.site_num
pol=gpd.read_file(p/'counties.geojson')
print('crs',pol.crs,'PA polygons',sum(pol.STATEFP.astype(str).str.zfill(2)=='42'))
pa_pol=pol[pol.STATEFP.astype(str).str.zfill(2)=='42'].copy()
pts=gpd.GeoDataFrame(sites,geometry=gpd.points_from_xy(sites.longitude,sites.latitude),crs='EPSG:4326')
# within
j=gpd.sjoin(pts,pa_pol[['GEOID','STATEFP','COUNTYFP','NAME','geometry']],how='left',predicate='within')
print('sites',len(sites),'joined rows',len(j),'matched',j.GEOID.notna().sum())
print(j[['site_id','latitude','longitude','GEOID','NAME']].to_string(index=False))
print('match totals',j.groupby(['county_fips','COUNTYFP'],dropna=False).size().to_dict())
