import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; pm=pd.read_csv(os.path.join(D,'pm25_daily.csv')); pm=pm[pm.state_fips.eq(12)].drop_duplicates(['county_fips','site_num','latitude','longitude'])
co=gpd.read_file(os.path.join(D,'counties.geojson')); co=co[co.STATEFP.astype(str).str.zfill(2)=='12']
pts=gpd.GeoDataFrame(pm,geometry=gpd.points_from_xy(pm.longitude,pm.latitude),crs='EPSG:4326')
# map by location via within; actual county key available
j=gpd.sjoin(pts,co[['GEOID','geometry']],how='left',predicate='within')
print('sites',len(pts),'unmatched',j.GEOID.isna().sum(),'county id mismatch',sum(j.GEOID.notna() & (j.GEOID.str[-3:].astype(int)!=j.county_fips)))
print('coord ranges',pm.latitude.min(),pm.latitude.max(),pm.longitude.min(),pm.longitude.max())