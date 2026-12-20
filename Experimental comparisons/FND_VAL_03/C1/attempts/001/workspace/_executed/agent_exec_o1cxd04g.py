from pathlib import Path
import os,pandas as pd
w=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'county_service_accounts.csv',dtype={'GEOID':str}); r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'statewide_reconciliation.csv')
# facility assignment frequencies
from collections import Counter
cnt=Counter()
for val in w.facility_ids_20km.dropna(): cnt.update(str(val).split(';'))
print('max assigned counties',max(cnt.values()),'facility IDs multiple',sum(v>1 for v in cnt.values()),'missing id count union',r[(r.distance_km==20)&(r.measure=='Unique-union facilities with missing beds')].value.iloc[0])
print('min/max rate',w.beds_per_1000_population_20km.min(),w.loc[w.beds_per_1000_population_20km.idxmin(),'county'],w.beds_per_1000_population_20km.max(),w.loc[w.beds_per_1000_population_20km.idxmax(),'county'])
print('changed county rows:'); print(w.loc[w.recorded_beds_10km!=w.recorded_beds_20km,['county','recorded_beds_20km','recorded_beds_10km','beds_per_1000_population_20km','beds_per_1000_population_10km','rate_pct_change_10km_vs_20km']].to_string(index=False))
