import os,pandas as pd, geopandas as gpd, numpy as np
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
a=pd.read_csv(os.path.join(D,'acs_pa.csv'),dtype={'GEOID':str});
g=gpd.read_file(os.path.join(D,'tracts_pa.gpkg')); g=g[g.STATEFP=='42'].copy()
g['GEOID']=g.GEOID.astype(str)
x=g.merge(a[['GEOID','total_population_est']],on='GEOID',how='left',validate='one_to_one')
print('missing pop',x.total_population_est.isna().sum(), 'total',x.total_population_est.sum())
# Sites all PA with valid 2024 obs
p=pd.read_csv(os.path.join(D,'pm25_daily.csv'),parse_dates=['date_local'])
p=p[(p.date_local.dt.year==2024)&p.state_fips.eq(42)&p.pm25_daily_mean.notna()&p.latitude.notna()&p.longitude.notna()].copy()
# station key: fips/county/site_num; potential coordinates within site vary?
s=p.groupby(['state_fips','county_fips','site_num']).agg(lat=('latitude','median'),lon=('longitude','median'),n_obs=('pm25_daily_mean','count'),pocs=('poc','nunique')).reset_index()
# PA sites spatially relevant after project; geometry
sites=gpd.GeoDataFrame(s,geometry=gpd.points_from_xy(s.lon,s.lat),crs=4326).to_crs(26917)
x=x.to_crs(26917)
al=x[x.COUNTYFP=='003'].copy()
buff=sites.geometry.buffer(5000)
U=unary_union(list(buff));
# sites intersect Allegheny County tract area or buffers hit target tracts
mask=sites.geometry.buffer(5000).apply(lambda z: any(z.intersects(t) for t in al.geometry))
near=sites[mask]
print('PA 2024 stations',len(sites),'near Allegheny tracts',len(near))
print(near[['county_fips','site_num','lat','lon','n_obs','pocs']].to_string(index=False))
for nm, st in [('allPA',sites),('AlleghenyOnly',sites[sites.county_fips==3])]:
 U=unary_union(list(st.geometry.buffer(5000)))
 inter=x.geometry.intersection(U).area>0
 full=x.geometry.apply(lambda t: U.covers(t))
 # area weighted proportion
 frac=x.geometry.intersection(U).area/x.geometry.area
 print(nm,'tracts intersect',int(inter.sum()),'full',int(full.sum()),'lower',int(x.loc[full,'total_population_est'].sum()),'upper',int(x.loc[inter,'total_population_est'].sum()),'areal',round((frac*x.total_population_est).sum()),'target pop share',round((frac*x.total_population_est).sum()/al.total_population_est.sum()*100,2))
 intera=al.geometry.intersection(U).area>0; fulla=al.geometry.apply(lambda t: U.covers(t)); fraca=al.geometry.intersection(U).area/al.geometry.area
 print('  Allegheny target lower upper area',al.loc[fulla,'total_population_est'].sum(),al.loc[intera,'total_population_est'].sum(),round((fraca*al.total_population_est).sum()),'tracts',sum(intera),sum(fulla))
print('Population county',al.total_population_est.sum())