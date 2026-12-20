import pandas as pd, geopandas as gpd, pathlib, os
base=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(base/'pm25_daily.csv',dtype={'state_fips':'string','county_fips':'string','site_num':'string','poc':'string'}); pa=d[(d.state_fips=='42') & d.date_local.str.startswith('2024')].copy();
s=pa.groupby(['state_fips','county_fips','site_num'],as_index=False).agg(latitude=('latitude','median'),longitude=('longitude','median'),rows=('date_local','size'),coord_n=('latitude','nunique'))
c=gpd.read_file(base/'counties.geojson'); c=c[c.STATEFP=='42'][['GEOID','NAME','geometry']]
pts=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.longitude,s.latitude),crs=4326)
# within or covers, spatial join intersects
j=gpd.sjoin(pts,c,how='left',predicate='intersects')
print('sites',len(s),'no match',j.GEOID.isna().sum(),'multi matches',j.groupby(['state_fips','county_fips','site_num']).GEOID.nunique().gt(1).sum())
j['source_geoid']=j.state_fips+j.county_fips
mis=j[j.GEOID.notna() & (j.GEOID != j.source_geoid)]
print('mismatches',len(mis)); print(mis[['source_geoid','site_num','latitude','longitude','GEOID','NAME','rows']].to_string(index=False))
# identical coordinates across identifiers
print('duplicate coordinate sites')
print(s.groupby(['latitude','longitude']).filter(lambda x:len(x)>1).sort_values(['latitude','longitude']).to_string(index=False))
# all coordinate observations range
print('extent',pa.latitude.min(),pa.latitude.max(),pa.longitude.min(),pa.longitude.max())
