import pandas as pd, os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); p=W/'miami_facility_sensitivity.csv'; x=pd.read_csv(p)
for s in ['all_records','open_any_type','open_general_acute_care']:
 d=x[s+'_distance_miles']
 print(s, 'n',d.notna().sum(),'median',round(d.median(),3),'mean',round(d.mean(),3),'p90',round(d.quantile(.9),3),'max',round(d.max(),3),'unique IDs',x[s+'_nearest_hospital_id'].nunique())
print('duplicate geoid',x.GEOID.duplicated().sum(),'missing',x.isna().sum().to_dict())
print('unique facility ID?', pd.read_csv(os.path.join(os.environ['AGENT_DATA_DIR'],'hospitals.csv')).hospital_id.duplicated().sum())
print('ID changes vs all',[(s,(x[s+'_nearest_hospital_id']!=x['all_records_nearest_hospital_id']).sum()) for s in ['open_any_type','open_general_acute_care']])