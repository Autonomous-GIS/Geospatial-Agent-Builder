import pandas as pd, os
from pathlib import Path
h=pd.read_csv(Path(os.environ['AGENT_DATA_DIR'])/'hospitals.csv')
print(h[(h.state=='TX')&(h.status=='OPEN')].head(10)[['hospital_id','name','county','latitude','longitude','type']].to_string(index=False))
r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
print('types',r.dtypes.to_dict()); print('sample nearest',r.sort_values('nearest_open_hospital_km').head(4)[['GEOID','nearest_open_hospital_id','nearest_open_hospital_name','nearest_open_hospital_county','nearest_open_hospital_km']].to_string(index=False))
print('POV quantiles',r.poverty_rate.quantile([.5,.75,.9]).to_dict())
for q in [.5,.75,.9]:
 c=r.poverty_rate.quantile(q)
 for d in [5,10,15]:
  sel=(r.poverty_rate>=c)&(r.nearest_open_hospital_km>d)
  print(q,d,sel.sum(),r.loc[sel,'total_population_est'].sum())
