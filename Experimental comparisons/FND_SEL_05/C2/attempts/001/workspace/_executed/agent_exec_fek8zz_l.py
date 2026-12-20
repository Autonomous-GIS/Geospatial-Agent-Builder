import pandas as pd, os
r=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv'); v=r.known_beds_per_1000_pop_10km.dropna(); near=r[r.open_facilities_10km>0]
print('pop',r.population_estimate.sum(),'king tracts',len(r))
print('nearby count valid ratio',len(near),len(v),'median/quantiles',v.quantile([.1,.25,.5,.75,.9]).round(1).to_dict())
print('bed unknown tracts',int((r.facilities_unknown_beds_10km>0).sum()),'tracts near with all bed unknown',int((near.known_beds_per_1000_pop_10km.isna()).sum()),'no facilities within10',int((r.open_facilities_10km==0).sum()))
print('5/15 ratio valid',r.known_beds_per_1000_pop_5km.notna().sum(),r.known_beds_per_1000_pop_15km.notna().sum())
print('lowest3',r.dropna(subset=['known_beds_per_1000_pop_10km']).nsmallest(3,'known_beds_per_1000_pop_10km')[['GEOID','known_beds_per_1000_pop_10km','known_beds_per_1000_pop_10km_pctile_king','nearest_open_distance_km','open_facilities_10km','facilities_unknown_beds_10km']].to_dict('records'))
