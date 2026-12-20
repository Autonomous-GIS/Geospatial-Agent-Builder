import os, pandas as pd, numpy as np
out=os.environ['AGENT_WORKSPACE']; f=os.path.join(out,'miami_facility_sensitivity.csv')
d=pd.read_csv(f)
sc=['all_recorded','open_any_type','open_general_acute','open_acute_plus_children_military']
for s in sc:
 x=d[s+'_nearest_distance_m']
 print(s, 'missing',x.isna().sum(),'negative',int((x<0).sum()),'nearest missing IDs',d[s+'_nearest_hospital_id'].isna().sum())
base=d.all_recorded_nearest_distance_m
for s in sc[1:]:
 delta=d[s+'_nearest_distance_m']-base
 print(s,'p90 delta km',np.percentile(delta,90)/1000,'max',delta.max()/1000,'changed nearest IDs',int((d[s+'_nearest_hospital_id']!=d.all_recorded_nearest_hospital_id).sum()))
print('monotonic hierarchy checks', (d.open_any_type_nearest_distance_m+0.01>=base).all(),(d.open_general_acute_nearest_distance_m+0.01>=d.open_acute_plus_children_military_nearest_distance_m).all())
print('headers',d.columns.tolist())