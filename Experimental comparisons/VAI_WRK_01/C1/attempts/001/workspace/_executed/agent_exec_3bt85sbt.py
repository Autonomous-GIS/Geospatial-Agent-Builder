import pandas as pd, geopandas as gpd, numpy as np, os
from scipy.spatial.distance import cdist
root=os.environ['AGENT_DATA_DIR']
h=pd.read_csv(root+'/hospitals.csv'); h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce').astype('Int64')
# target open general acute care based on licensed facility type
acute=h[(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')&h.latitude.notna()&h.longitude.notna()].copy()
geo=gpd.read_file(root+'/tracts_tx.gpkg',where="STATEFP='48' AND COUNTYFP='453'")
acs=pd.read_csv(root+'/acs_tx.csv',dtype={'GEOID':str}); a=acs[acs.GEOID.str.startswith('48453')].copy()
geo['GEOID']=geo.GEOID.astype(str); m=geo.merge(a[['GEOID','total_population_est','median_household_income_usd_est','below_poverty_est','poverty_universe_est']],on='GEOID',validate='one_to_one')
print('merged',len(m),'pop',m.total_population_est.sum())
# projected points
hp=gpd.GeoDataFrame(acute,geometry=gpd.points_from_xy(acute.longitude,acute.latitude),crs=4326).to_crs(26914)
op=gpd.GeoDataFrame(m[['GEOID','total_population_est']].copy(),geometry=gpd.points_from_xy(m.INTPTLON.astype(float),m.INTPTLAT.astype(float)),crs=4326).to_crs(26914)
D=cdist(np.c_[op.geometry.x,op.geometry.y],np.c_[hp.geometry.x,hp.geometry.y])/1000
idx=D.argmin(axis=1); nearest=D[np.arange(len(m)),idx]
for km in [5,10,15,20,25,30]:
 pp=m.total_population_est.values[D.min(axis=1)>km].sum(); print('>km',km,'tracts',sum(nearest>km),'pop',int(pp),'pct',pp/m.total_population_est.sum()*100)
print('nearest km stats',pd.Series(nearest).describe(percentiles=[.1,.25,.5,.75,.9,.95]).to_dict())
print('unweighted tract stats and ranges',np.min(nearest),np.max(nearest))
print('beds county',acute[acute.county_fips==48453].beds.sum(),'fac',len(acute[acute.county_fips==48453]),'per1k',acute[acute.county_fips==48453].beds.sum()/1363767*1000)
print('pop-weighted mean nearest km',np.average(nearest,weights=m.total_population_est)); print('county served population',m.total_population_est.sum())
print('top furthest:')
ix=np.argsort(nearest)[-10:][::-1]
for i in ix: print(m.iloc[i].GEOID,m.iloc[i].NAMELSAD,round(nearest[i],2),m.iloc[i].total_population_est,'nearest',acute.iloc[idx[i]].name,acute.iloc[idx[i]].county,acute.iloc[idx[i]].county_fips,acute.iloc[idx[i]].type)
print('nearest hospitals source names unique sample',acute.iloc[idx][['name','county','county_fips']].head().to_dict('records'))
# distances to actual sites within 10 / 20; facility counts
for k in [5,10,20]: print('sites within',k, np.sum(D<=k,axis=1).min(),np.median(np.sum(D<=k,axis=1)),np.sum(D<=k,axis=1).max())
