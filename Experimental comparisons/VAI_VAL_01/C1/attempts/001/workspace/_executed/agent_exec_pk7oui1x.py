import geopandas as gpd,pandas as pd,os
D=os.environ['AGENT_DATA_DIR']; pm=pd.read_csv(os.path.join(D,'pm25_daily.csv')); pm=pm[pm.state_fips.eq(12)].drop_duplicates(['county_fips','site_num','latitude','longitude'])
co=gpd.read_file(os.path.join(D,'counties.geojson')); co=co[co.STATEFP.astype(str).str.zfill(2)=='12']
pts=gpd.GeoDataFrame(pm,geometry=gpd.points_from_xy(pm.longitude,pm.latitude),crs=4326)
j=gpd.sjoin(pts,co[['GEOID','NAME','geometry']],how='left',predicate='within')
print(j.loc[j.GEOID.notna() & (j.GEOID.str[-3:].astype(int)!=j.county_fips),['county_fips','site_num','latitude','longitude','GEOID','NAME']].to_string(index=False))
