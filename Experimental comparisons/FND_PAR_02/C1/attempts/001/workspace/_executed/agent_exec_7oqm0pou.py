import os, pandas as pd, numpy as np
root=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
h=pd.read_csv(os.path.join(root,'hospitals.csv'))
p=pd.read_csv(os.path.join(root,'county_population.csv'))
azpop=p[(p.state_fips==4)&(p.state_name=='Arizona')].copy()
# GEOID is authoritative full county identifier; hospital county_fips values are full FIPS
azh=h[(h.state=='AZ')&(h.status=='OPEN')].copy()
# aggregate facility record metrics, reporting only known beds as observed capacity
agg=(azh.assign(bed_reported=azh.beds.notna().astype(int), beds_observed=azh.beds.fillna(0))
     .groupby('county_fips',as_index=False)
     .agg(open_facility_records=('hospital_id','size'),
          open_facilities_with_reported_beds=('bed_reported','sum'),
          recorded_beds=('beds_observed','sum')))
agg['open_facilities_missing_beds']=agg.open_facility_records-agg.open_facilities_with_reported_beds
result=azpop.merge(agg,left_on='GEOID',right_on='county_fips',how='left')
for col in ['open_facility_records','open_facilities_with_reported_beds','open_facilities_missing_beds','recorded_beds']:
 result[col]=result[col].fillna(0).astype(int)
result['beds_per_1000']=result.recorded_beds/result.population_2024*1000
result['rank_by_beds_per_1000']=result.beds_per_1000.rank(method='min',ascending=False).astype(int)
result=result.rename(columns={'GEOID':'county_fips','county_name':'county'})
result=result[['county_fips','county','population_2024','open_facility_records','open_facilities_with_reported_beds','open_facilities_missing_beds','recorded_beds','beds_per_1000','rank_by_beds_per_1000']]
result=result.sort_values(['rank_by_beds_per_1000','county']).reset_index(drop=True)
result['beds_per_1000']=result['beds_per_1000'].round(3)
path=os.path.join(out,'county_bed_rates.csv'); result.to_csv(path,index=False)
# validation and comparison stats
print(result.to_string(index=False))
print('\nSummary: total open AZ facility records',len(azh),'beds reported',azh.beds.notna().sum(),'beds sum',azh.beds.sum(),'missing',azh.beds.isna().sum())
print('total population',azpop.population_2024.sum(),'pooled rate',azh.beds.sum()/azpop.population_2024.sum()*1000)
print('files',path)