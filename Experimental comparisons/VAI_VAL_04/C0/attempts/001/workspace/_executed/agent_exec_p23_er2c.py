# inspect nearest stations to Allegheny county tract union and correctly calculate per target
import os,pandas as pd,geopandas as gpd
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']
a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str});g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'));g['GEOID']=g.GEOID.astype(str); x=g.merge(a[['GEOID','total_population_est']],on='GEOID').to_crs(26917); al=x[x.COUNTYFP=='003'].copy(); countygeom=unary_union(list(al.geometry))
p=pd.read_csv(os.path.join(D,'pm25_daily.csv'),parse_dates=['date_local']);p=p[(p.date_local.dt.year==2024)&p.state_fips.eq(42)&p.pm25_daily_mean.notna()]
s=p.groupby(['state_fips','county_fips','site_num']).agg(lat=('latitude','median'),lon=('longitude','median'),n_obs=('pm25_daily_mean','count')).reset_index(); sites=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.lon,s.lat),crs=4326).to_crs(26917)
s['dist_km']=[pt.distance(countygeom)/1000 for pt in sites.geometry]
print(s.sort_values('dist_km')[['county_fips','site_num','lat','lon','n_obs','dist_km']].head(16).to_string(index=False))
for name,st in [('all',sites),('county',sites[sites.county_fips==3])]:
 U=unary_union(list(st.geometry.buffer(5000)))
 full=al.geometry.apply(U.covers); inter=al.geometry.apply(lambda t:t.intersection(U).area > 0)
 frac=al.geometry.intersection(U).area/al.geometry.area
 print(name, int(full.sum()), int(inter.sum()),int(al.loc[full,'total_population_est'].sum()),int(al.loc[inter,'total_population_est'].sum()),int(round((frac*al.total_population_est).sum())))