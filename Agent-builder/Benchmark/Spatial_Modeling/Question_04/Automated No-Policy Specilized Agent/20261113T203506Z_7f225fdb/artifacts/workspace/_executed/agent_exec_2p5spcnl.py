import os,json,pandas as pd, geopandas as gpd, numpy as np
W=os.environ['AGENT_WORKSPACE']; D=os.environ['AGENT_DATA_DIR']
for f in ['pm25_candidate_point_differences.csv','pm25_nearest_monitor_screening.csv','skill_task_state.json']:
 p=os.path.join(W,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
z=pd.read_csv(os.path.join(W,'pm25_candidate_point_differences.csv')); x=pd.read_csv(os.path.join(W,'pm25_nearest_monitor_screening.csv')); s=json.load(open(os.path.join(W,'skill_task_state.json')))
print('point diff counts',len(z),z.difference_b_minus_a.round(6).value_counts().to_dict())
print('diff bounds', z[z.difference_b_minus_a!=0][['location_id']].iloc[[0,-1]].values.ravel().tolist())
print('point A/B mins means max',*[float(z[f'predicted_ug_m3_{v}'].mean()) for v in ['a','b']])
for label,y in [('hull',x[x.within_prediction_convex_hull]),('affected hull',x[x.within_prediction_convex_hull & ((x.candidate_b_nearest_ug_m3-x.candidate_a_nearest_ug_m3)>1e-8)])]:
 print(label,'n',len(y))
 for c in ['candidate_a','candidate_b']:
  e=y[c+'_error_ug_m3']; print(c,round(e.mean(),6),round(e.abs().mean(),6),round(np.sqrt((e**2).mean()),6))
print('dist hull median',x[x.within_prediction_convex_hull].nearest_distance_km.median(),'all max',x.nearest_distance_km.max())
print('state claims',s['verified_results']['candidate_A_B_equal_points'],s['verified_results']['candidate_A_B_different_points'])