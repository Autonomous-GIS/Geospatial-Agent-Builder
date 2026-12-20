import pandas as pd,os,numpy as np
r=pd.read_csv(os.environ['AGENT_WORKSPACE']+'/results.csv')
print(r.columns.tolist())
x=r[r.open_facilities_10km>0]; v=x.known_beds_per_1000_pop_10km.dropna(); print('10km',len(x),'valid',len(v),'quartiles',v.quantile([0,.1,.25,.5,.75,.9,1]).to_dict(),'known bed coverage median',x.known_bed_facility_share_10km.median(),'zero bed recorded',sum(x.known_beds_10km==0),'facilities with null bed',sum(x.facilities_unknown_beds_10km>0))
cols=['GEOID','NAME','population_estimate','nearest_open_distance_km','open_facilities_10km','known_beds_10km','facilities_unknown_beds_10km','known_bed_facility_share_10km','known_beds_per_1000_pop_10km']
print('lowest valid:'); print(x.dropna(subset=['known_beds_per_1000_pop_10km']).sort_values('known_beds_per_1000_pop_10km')[cols].head(12).to_string(index=False))
print('near site, no known capacity:'); print(x[x.known_beds_per_1000_pop_10km.isna()][cols].head(10).to_string(index=False))
print('all types versus acute total 10km',r.known_beds_10km.sum(),r.known_general_acute_beds_10km.sum(),'acute tracts',sum(r.open_general_acute_facilities_10km>0))
print('King county hospital counts by open',r.nearest_open_distance_km.describe().to_dict())