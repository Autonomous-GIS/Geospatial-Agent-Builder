import os, pandas as pd
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv')
azp=pop[pop.state_name.eq('Arizona') & pop.state_fips.eq(4)].copy()
openf=h[(h.state.eq('AZ')) & h.status.eq('OPEN')].copy()
openf['facility_geoid']=openf.county_fips
agg=openf.groupby('facility_geoid',as_index=False).agg(open_facilities=('hospital_id','size'),facilities_with_reported_beds=('beds','count'),facilities_missing_beds=('beds',lambda x:x.isna().sum()),recorded_beds=('beds','sum'))
out=azp[['GEOID','county_fips','county_name','population_2024']].merge(agg,left_on='GEOID',right_on='facility_geoid',how='left',validate='one_to_one')
for c in ['open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds']:
 out[c]=out[c].fillna(0)
out['beds_per_1000_population']=out.recorded_beds/out.population_2024*1000
out['rank_by_beds_per_1000']=out.beds_per_1000_population.rank(method='min',ascending=False).astype(int)
out=out.rename(columns={'county_name':'county','population_2024':'population_2024'})
out=out.sort_values(['rank_by_beds_per_1000','GEOID'])
out=out[['rank_by_beds_per_1000','GEOID','county','population_2024','open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds','beds_per_1000_population']]
out=out.rename(columns={'GEOID':'county_fips'})
for c in ['county_fips','population_2024','open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds']:
 out[c]=out[c].astype(int)
out['beds_per_1000_population']=out.beds_per_1000_population.round(3)
out.to_csv(os.path.join(W,'county_bed_rates.csv'),index=False)
print(out.to_string(index=False));print('beds total',out.recorded_beds.sum())