import os, pandas as pd, numpy as np
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(D+'/hospitals.csv'); pop=pd.read_csv(D+'/county_population.csv')
# restrict population to Arizona and facilities to Arizona's explicitly marked records
azp=pop[pop.state_name.eq('Arizona') & pop.state_fips.eq(4)].copy()
azh=h[h.state.eq('AZ')].copy()
# All OPEN facility types retained; only numeric/nonmissing beds can contribute to reported capacity.
openf=azh[azh.status.eq('OPEN')].copy()
agg=(openf.groupby('county_fips',as_index=False).agg(
 open_facilities=('hospital_id','size'),
 facilities_with_reported_beds=('beds','count'),
 facilities_missing_beds=('beds',lambda x:x.isna().sum()),
 recorded_beds=('beds','sum')))
out=azp[['GEOID','county_fips','county_name','population_2024']].merge(agg,on='county_fips',how='left',validate='one_to_one')
for c in ['open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds']:
 out[c]=out[c].fillna(0)
out['beds_per_1000_population']=out.recorded_beds/out.population_2024*1000
out['rank_by_beds_per_1000']=out.beds_per_1000_population.rank(method='min',ascending=False).astype(int)
out=out.sort_values(['rank_by_beds_per_1000','county_fips'])
out=out.rename(columns={'GEOID':'geoid','county_fips':'county_fips','county_name':'county','population_2024':'population_2024'})
out=out[['rank_by_beds_per_1000','county_fips','county','population_2024','open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds','beds_per_1000_population']]
out['county_fips']=out.county_fips.astype(int)
out['population_2024']=out.population_2024.astype(int)
for c in ['open_facilities','facilities_with_reported_beds','facilities_missing_beds','recorded_beds']:
 out[c]=out[c].astype(int)
out['beds_per_1000_population']=out.beds_per_1000_population.round(3)
out.to_csv(os.path.join(W,'county_bed_rates.csv'),index=False)
print(out.to_string(index=False))
print('Total counties',len(out),'open rows',len(openf),'bed reported',openf.beds.count(),'missing',openf.beds.isna().sum(),'sum beds',openf.beds.sum())