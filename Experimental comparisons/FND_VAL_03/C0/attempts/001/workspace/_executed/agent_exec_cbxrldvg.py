# Build output artifacts from current computed geometry/distance objects
import os, pandas as pd, numpy as np
out=os.environ['AGENT_WORKSPACE']
# map hospital id to row; ensure key consistent
rows={r.hospital_id:r for _,r in azop.iterrows()}
service=[]
for _,pr in azpop.sort_values('county_name').iterrows():
 fips=pr.county_fips
 rec={'county_fips':fips,'county_name':pr.county_name,'population_2024':int(pr.population_2024)}
 for km in [20,10]:
  lim=km*1000
  ids=sorted([hid for hid,dd in D.items() if dd.get(fips,np.nan)<=lim])
  subset=pd.DataFrame([rows[i] for i in ids]) if ids else pd.DataFrame(columns=azop.columns)
  known=subset.beds.notna().sum() if len(subset) else 0
  beds=subset.beds.sum(min_count=1) if len(subset) else 0
  beds=0 if pd.isna(beds) else float(beds)
  rec[f'open_facilities_{km}km']=len(ids)
  rec[f'bed_known_facilities_{km}km']=int(known)
  rec[f'bed_missing_facilities_{km}km']=int(len(ids)-known)
  rec[f'known_beds_{km}km']=beds
  rec[f'known_beds_per_1000_{km}km']=beds/int(pr.population_2024)*1000
  rec[f'hospital_ids_{km}km']=';'.join(str(x) for x in ids)
 service.append(rec)
sdf=pd.DataFrame(service)
sdf.to_csv(out+'/county_service_accounts.csv',index=False,float_format='%.6f')
# reconciliation
population=int(azpop.population_2024.sum())
recs=[]
for km in [10,20]:
 lim=km*1000
 assignments=[(hid,fips) for hid,dd in D.items() for fips,dist in dd.items() if pd.notna(dist) and dist<=lim]
 ids=sorted(set(hid for hid,fips in assignments))
 assigned_rows=[rows[hid] for hid,fips in assignments]
 uniq_rows=[rows[hid] for hid in ids]
 sum_beds=sum(float(r.beds) for r in assigned_rows if pd.notna(r.beds))
 uniq_beds=sum(float(r.beds) for r in uniq_rows if pd.notna(r.beds))
 missing_assign=sum(pd.isna(r.beds) for r in assigned_rows)
 missing_unique=sum(pd.isna(r.beds) for r in uniq_rows)
 counties_with= s_df if False else None
 recs.append({'scope':f'county_boundary_band_{km}km','distance_km':km,'county_assignment_facility_count':len(assignments),'unique_open_facilities_in_union':len(ids),'duplicate_assignments_excess':len(assignments)-len(ids),'unique_open_facilities_not_in_any_county_band':len(azop)-len(ids),'county_assignment_known_beds_sum':sum_beds,'unique_union_known_beds':uniq_beds,'county_assignment_bed_missing_facility_assignments':int(missing_assign),'unique_union_bed_missing_facilities':int(missing_unique),'sum_county_account_beds_per_1000_state_population':sum_beds/population*1000,'deduplicated_union_beds_per_1000_state_population':uniq_beds/population*1000,'county_population_denominator_sum':population,'all_AZ_open_facilities':len(azop),'all_AZ_open_known_beds':float(azop.beds.sum()),'all_AZ_open_bed_missing_facilities':int(azop.beds.isna().sum()),'all_AZ_open_known_beds_per_1000_state_population':azop.beds.sum()/population*1000})
# state scope row all facilities: no county boundary account / full-state enumeration
recs.append({'scope':'all_AZ_open_facilities_reference','distance_km':np.nan,'county_assignment_facility_count':np.nan,'unique_open_facilities_in_union':len(azop),'duplicate_assignments_excess':0,'unique_open_facilities_not_in_any_county_band':0,'county_assignment_known_beds_sum':np.nan,'unique_union_known_beds':float(azop.beds.sum()),'county_assignment_bed_missing_facility_assignments':np.nan,'unique_union_bed_missing_facilities':int(azop.beds.isna().sum()),'sum_county_account_beds_per_1000_state_population':np.nan,'deduplicated_union_beds_per_1000_state_population':azop.beds.sum()/population*1000,'county_population_denominator_sum':population,'all_AZ_open_facilities':len(azop),'all_AZ_open_known_beds':float(azop.beds.sum()),'all_AZ_open_bed_missing_facilities':int(azop.beds.isna().sum()),'all_AZ_open_known_beds_per_1000_state_population':azop.beds.sum()/population*1000})
rdf=pd.DataFrame(recs)
rdf.to_csv(out+'/statewide_reconciliation.csv',index=False,float_format='%.6f')
print(sdf.drop(columns=[c for c in sdf if 'hospital_ids' in c]).to_string(index=False))
print('\n',rdf.to_string(index=False))