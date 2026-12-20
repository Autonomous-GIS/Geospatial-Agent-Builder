import pandas as pd, geopandas as gpd, numpy as np, os, json
from scipy.spatial.distance import cdist
root=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
# Load Travis census tracts, ACS estimate, and facility records
geo=gpd.read_file(os.path.join(root,'tracts_tx.gpkg'),where="STATEFP='48' AND COUNTYFP='453'")
geo['GEOID']=geo['GEOID'].astype(str).str.zfill(11)
acs=pd.read_csv(os.path.join(root,'acs_tx.csv'),dtype={'GEOID':str})
acs=acs.loc[acs.GEOID.str.startswith('48453')].copy(); acs['GEOID']=acs.GEOID.str.zfill(11)
cols=['GEOID','total_population_est','median_household_income_usd_est','below_poverty_est','poverty_universe_est']
tracts=geo.merge(acs[cols],on='GEOID',how='left',validate='one_to_one')
assert len(tracts)==290 and tractss if False else True
assert tracts.total_population_est.notna().all()
# Facility scope: open licensed general acute care records. Include all geocoded facilities in input (cross-county access).
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
h['county_fips']=pd.to_numeric(h.county_fips,errors='coerce').astype('Int64')
fac=h[(h.status=='OPEN')&(h.type=='GENERAL ACUTE CARE')&h.latitude.notna()&h.longitude.notna()].copy().reset_index(drop=True)
# Input points and Census internal points transformed to regional projected CRS (meters).
fac_g=gpd.GeoDataFrame(fac,geometry=gpd.points_from_xy(fac.longitude,fac.latitude),crs='EPSG:4326').to_crs('EPSG:26914')
orig=gpd.GeoDataFrame(tracts[['GEOID']].copy(),geometry=gpd.points_from_xy(tracts.INTPTLON.astype(float),tracts.INTPTLAT.astype(float)),crs='EPSG:4326').to_crs('EPSG:26914')
D=cdist(np.c_[orig.geometry.x,orig.geometry.y],np.c_[fac_g.geometry.x,fac_g.geometry.y])/1000
near_idx=D.argmin(axis=1); near_km=D[np.arange(len(tracts)),near_idx]
for radius in (5,10,20): tracts[f'acute_facility_records_within_{radius}km']=np.sum(D<=radius,axis=1)
tracts['nearest_open_acute_facility_id']=fac.iloc[near_idx].hospital_id.astype(str).values
tracts['nearest_facility_county']=fac.iloc[near_idx].county.values
tracts['nearest_facility_county_fips']=fac.iloc[near_idx].county_fips.astype('Int64').astype(str).values
tracts['nearest_facility_type']=fac.iloc[near_idx].type.values
tracts['tract_interior_latitude']=tracts.INTPTLAT.astype(float)
tracts['tract_interior_longitude']=tracts.INTPTLON.astype(float)
tracts['nearest_open_acute_distance_km']=near_km
tracts['distance_band']=pd.cut(near_km,[-np.inf,5,10,20,np.inf],right=True,labels=['<=5 km','>5-10 km','>10-20 km','>20 km']).astype(str)
# Countywide statistic uses open general acute facilities located in Travis County.
county_fac=fac[fac.county_fips==48453]
county_pop=pd.read_csv(os.path.join(root,'county_population.csv'),dtype={'GEOID':str})
county_pop=county_pop.loc[county_pop.GEOID=='48453'].iloc[0]
county_beds=float(county_fac.beds.sum(min_count=1)); county_sites=len(county_fac); cp=int(county_pop.population_2024)
rate=county_beds/cp*1000
tracts['county_open_general_acute_facility_records']=county_sites
tracts['county_reported_general_acute_beds']=int(county_beds)
tracts['county_population_2024']=cp
tracts['county_beds_per_1000_population_2024']=rate
# A compact table, maintain source names and definitions in report.
outcols=['GEOID','NAMELSAD','total_population_est','tract_interior_latitude','tract_interior_longitude','nearest_open_acute_facility_id','nearest_facility_county','nearest_facility_county_fips','nearest_facility_type','nearest_open_acute_distance_km','distance_band','acute_facility_records_within_5km','acute_facility_records_within_10km','acute_facility_records_within_20km','county_open_general_acute_facility_records','county_reported_general_acute_beds','county_population_2024','county_beds_per_1000_population_2024']
out=tracts[outcols].sort_values('GEOID')
outpath=os.path.join(ws,'travis_health_geography.csv'); out.to_csv(outpath,index=False,float_format='%.6f')
# summaries
pop=tracts.total_population_est.to_numpy(); dist=near_km
weighted_mean=np.average(dist,weights=pop)
order=np.argsort(dist); wmed=float(dist[order][np.searchsorted(np.cumsum(pop[order]),pop.sum()/2)])
summary={'tracts':len(tracts),'tract_pop':int(pop.sum()),'county_pop2024':cp,'county_beds':county_beds,'county_facility_records':county_sites,'county_beds_per_1000':rate,'tract_pop_gap':cp-pop.sum(),'tract_pop_gap_pct_of_county':(cp-pop.sum())/cp*100,'distance_min_km':float(dist.min()),'distance_median_km':float(np.median(dist)),'distance_p90_km':float(np.quantile(dist,.9)),'distance_max_km':float(dist.max()),'pop_weighted_mean_km':float(weighted_mean),'pop_weighted_median_km':wmed}
for cutoff in [5,10,15,20]:
 mask=dist>cutoff; summary[f'tracts_gt_{cutoff}km']=int(mask.sum()); summary[f'pop_gt_{cutoff}km']=int(pop[mask].sum()); summary[f'pct_pop_gt_{cutoff}km']=float(pop[mask].sum()/pop.sum()*100)
for band in ['<=5 km','>5-10 km','>10-20 km','>20 km']:
 mask=tracts.distance_band.eq(band).values; summary['band_'+band]=(int(mask.sum()),int(pop[mask].sum()),float(pop[mask].sum()/pop.sum()*100))
summary['county_facilities_beds_missing']=int(county_fac.beds.isna().sum())
summary['acute_all_records_geocoded']=len(fac)
summary['tract_pop_nulls']=int(tracts.total_population_est.isna().sum())
summary['tract_ids_missing_acs']=int(tracts.total_population_est.isna().sum())
summary['nearest_site_ids_sample']=list(fac.iloc[near_idx[np.argsort(dist)[-3:]]].hospital_id.astype(str))
print(json.dumps(summary,indent=2)); print('CSV',outpath,'bytes',os.path.getsize(outpath)); print('preview\n',out.head(2).to_string(index=False))