import os, json, pandas as pd, numpy as np, geopandas as gpd
from PIL import Image
w=os.environ['AGENT_WORKSPACE']; d=os.environ['AGENT_DATA_DIR']
# Check artifacts
files=['pm25_candidate_point_differences.csv','pm25_monitor_nearest_comparison.csv','pm25_disagreement_summary.json','pm25_disagreement_diagnostic.png','skill_task_state.json']
for f in files:
 p=os.path.join(w,f); print(f,os.path.exists(p),os.path.getsize(p) if os.path.exists(p) else None)
img=Image.open(os.path.join(w,'pm25_disagreement_diagnostic.png')); print('PNG',img.format,img.size,img.mode)
# independently verify source comparison and saved metric calculations
A=gpd.read_file(os.path.join(d,'pm25_candidate_a.gpkg')); B=gpd.read_file(os.path.join(d,'pm25_candidate_b.gpkg')); M=gpd.read_file(os.path.join(d,'pm25_2024_eligible_monitors.gpkg'))
pa=pd.read_csv(os.path.join(w,'pm25_candidate_point_differences.csv')); mm=pd.read_csv(os.path.join(w,'pm25_monitor_nearest_comparison.csv')); sm=json.load(open(os.path.join(w,'pm25_disagreement_summary.json')))
print('source counts',len(A),len(B),len(M),'csv counts',len(pa),len(mm))
print('diff raw count/magnitudes',int((np.abs(B.predicted_ug_m3.to_numpy()-A.predicted_ug_m3.to_numpy())>1e-9).sum()),np.unique(np.round(B.predicted_ug_m3.to_numpy()-A.predicted_ug_m3.to_numpy(),9),return_counts=True))
print('CSV differences align',np.max(np.abs(pa.b_minus_a_ug_m3.to_numpy()-(B.predicted_ug_m3.to_numpy()-A.predicted_ug_m3.to_numpy()))))
# Recalculate saved nearest errors from CSV directly, group by nearest diff
for group,sel in [('all',np.ones(len(mm),bool)),('diff',mm.nearest_b_minus_a_ug_m3.to_numpy()>0),('same',mm.nearest_b_minus_a_ug_m3.to_numpy()==0)]:
 print(group,int(sel.sum()))
 for pfx in ['nearest_a','nearest_b']:
  e=mm.loc[sel,pfx+'_error_ug_m3'].to_numpy()
  print(pfx,'bias/MAE/RMSE',round(e.mean(),6),round(np.abs(e).mean(),6),round(np.sqrt(np.mean(e**2)),6))
print('claimed A wins counts',int((np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_a_error_ug_m3'])<np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_b_error_ug_m3'])).sum()),'B wins',int((np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_a_error_ug_m3'])>np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_b_error_ug_m3'])).sum()),'ties',int((np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_a_error_ug_m3'])==np.abs(mm.loc[mm.nearest_b_minus_a_ug_m3>0,'nearest_b_error_ug_m3'])).sum()))
print('state key fields',json.load(open(os.path.join(w,'skill_task_state.json'))).keys())