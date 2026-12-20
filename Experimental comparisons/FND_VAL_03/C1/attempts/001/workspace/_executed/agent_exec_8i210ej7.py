from pathlib import Path
import os,pandas as pd
w=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'county_service_accounts.csv',dtype={'GEOID':str}); r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'statewide_reconciliation.csv')
ids=set()
for s in w.facility_ids_20km.dropna(): ids.update(str(s).split(';'))
print('missing baseline',w.facilities_missing_beds_20km.sum(),'assignments',w.open_facilities_20km.sum(),'unique',len(ids),'repeated assignments',w.open_facilities_20km.sum()-len(ids))
print('beds 20/10',w.recorded_beds_20km.sum(),w.recorded_beds_10km.sum(),'loss',w.recorded_beds_20km.sum()-w.recorded_beds_10km.sum())
print('county changed',sum(w.recorded_beds_10km!=w.recorded_beds_20km),'rate changed',sum(abs(w.rate_delta_10km_vs_20km)>1e-9))
print('summed-account beds / pop rate',w.recorded_beds_20km.sum()/w.population_2024.sum()*1000,w.recorded_beds_10km.sum()/w.population_2024.sum()*1000)
print(r[r.measure.str.contains('facility|recorded beds',case=False)][['distance_km','measure','value']].to_string(index=False))