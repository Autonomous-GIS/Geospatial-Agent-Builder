import os, pandas as pd, geopandas as gpd, numpy as np
from shapely.geometry import Point
r=os.environ['AGENT_DATA_DIR']; w=os.environ['AGENT_WORKSPACE']; os.makedirs(w,exist_ok=True)
# Travis County tract shapes and tract ACS estimates
t=gpd.read_file(r+'/tracts_tx.gpkg',where="STATEFP='48' AND COUNTYFP='453'")
a=pd.read_csv(r+'/acs_tx.csv',dtype={'GEOID':str}); a=a[a.GEOID.str.startswith('48453')].copy()
t['GEOID']=t.GEOID.astype(str); a['GEOID']=a.GEOID.astype(str)
t=t.merge(a[['GEOID','NAME','total_population_est']],on='GEOID',how='left',validate='one_to_one')
# tract interior representative points to avoid centroids outside polygons
rp=t.geometry.representative_point(); centers=gpd.GeoDataFrame(t[['GEOID','NAME','total_population_est']].copy(),geometry=rp,crs=t.crs)
centers=centers.to_crs('EPSG:3081')
# Hospitals: open general acute care, all Texas counties to allow nearby cross-county options
h=pd.read_csv(r+'/hospitals.csv'); h['latitude']=pd.to_numeric(h.latitude,errors='coerce'); h['longitude']=pd.to_numeric(h.longitude,errors='coerce'); h['beds']=pd.to_numeric(h.beds,errors='coerce')
acute=h[(h.state=='TX')&(h.status.str.upper()=='OPEN')&(h.type.str.upper()=='GENERAL ACUTE CARE')&h.latitude.notna()&h.longitude.notna()].copy()
acute_geo=gpd.GeoDataFrame(acute,geometry=gpd.points_from_xy(acute.longitude,acute.latitude),crs='EPSG:4326').to_crs('EPSG:3081')
# nearest Euclidean, projected meters
D=centers.geometry.apply(lambda p: acute_geo.geometry.distance(p).to_numpy()).tolist(); D=np.vstack(D); idx=D.argmin(axis=1); nearest=acute_geo.iloc[idx].reset_index(drop=True)
meters=D[np.arange(len(D)),idx]; miles=meters/1609.344
# nearest open acute facility located within Travis county for comparison
inside=acute_geo[acute_geo.county.eq('Travis')].copy(); Din=np.vstack(centers.geometry.apply(lambda p: inside.geometry.distance(p).to_numpy()).tolist()); idxin=Din.argmin(axis=1); nearestin=inside.iloc[idxin].reset_index(drop=True); minm=Din[np.arange(len(Din)),idxin]/1609.344
# Build one record per tract
out=pd.DataFrame({'GEOID':t.GEOID,'tract_name':t.NAME,'population_est':t.total_population_est,
 'representative_point_lon':rp.x,'representative_point_lat':rp.y,
 'nearest_open_acute_hospital_id':nearest.hospital_id.astype(str),'nearest_open_acute_hospital_name':nearest.name.values,
 'nearest_hospital_county':nearest.county.values,'distance_to_nearest_open_acute_miles':miles,
 'nearest_incounty_open_acute_hospital_id':nearestin.hospital_id.astype(str),'nearest_incounty_open_acute_hospital_name':nearestin.name.values,
 'distance_to_nearest_incounty_open_acute_miles':minm})
out['within_5_miles']=out.distance_to_nearest_open_acute_miles.le(5)
out['within_10_miles']=out.distance_to_nearest_open_acute_miles.le(10)
out['within_20_miles']=out.distance_to_nearest_open_acute_miles.le(20)
out.to_csv(w+'/travis_health_geography.csv',index=False,float_format='%.5f')
# aggregate and distribution
p=pd.read_csv(r+'/county_population.csv',dtype={'GEOID':str}); pop24=int(p.loc[p.GEOID.str.zfill(5).eq('48453'),'population_2024'].iloc[0])
county=acute[acute.county.eq('Travis')]; beds=county.beds.sum(min_count=1); beds_known=county.beds.notna().sum()
pop=out.population_est.fillna(0).clip(lower=0); total=pop.sum()
print('tracts',len(out),'missingpop',out.population_est.isna().sum(),'tract pop sum',total,'county pop2024',pop24)
print('acute all TX',len(acute),'in county',len(county),'known beds',beds_known,'beds sum',beds,'rate',beds/pop24*1000)
print('nearest distance min/median/p90/max',np.quantile(miles,[0,.5,.9,1]))
for th in [5,10,20]:
 mask=out[f'within_{th}_miles']; print('within',th,'tracts',int(mask.sum()),'pop',int(pop[mask].sum()),'pct',pop[mask].sum()/total*100)
print('weighted mean',np.average(miles,weights=pop),'weighted median',out.loc[np.argsort(miles)].iloc[np.searchsorted(np.cumsum(pop.iloc[np.argsort(miles)].values),total/2)].distance_to_nearest_open_acute_miles)
print('furthest rows',out.nlargest(8,'distance_to_nearest_open_acute_miles')[['GEOID','tract_name','population_est','distance_to_nearest_open_acute_miles','nearest_hospital_county']].to_string(index=False))
print('closest rows',out.nsmallest(4,'distance_to_nearest_open_acute_miles')[['GEOID','distance_to_nearest_open_acute_miles']].to_string(index=False))