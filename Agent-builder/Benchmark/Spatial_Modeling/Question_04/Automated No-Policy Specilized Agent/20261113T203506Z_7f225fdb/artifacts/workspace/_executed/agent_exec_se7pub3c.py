import os,json,pandas as pd
W=os.environ['AGENT_WORKSPACE'];f=os.path.join(W,'pm25_nearest_monitor_screening.csv');x=pd.read_csv(f); y=x[x.within_prediction_convex_hull]; changed=(y.candidate_b_nearest_ug_m3-y.candidate_a_nearest_ug_m3)>1e-8
for name,z in [('changed hull',y[changed]),('unchanged hull',y[~changed])]:
 print(name,len(z),{c:{'bias':float((z[c+'_error_ug_m3']).mean()),'MAE':float(abs(z[c+'_error_ug_m3']).mean()),'RMSE':float((z[c+'_error_ug_m3']**2).mean()**.5)} for c in ['candidate_a','candidate_b']})
print('hull nearest dist quantiles',y.nearest_distance_km.quantile([0,.5,.9,1]).to_dict())