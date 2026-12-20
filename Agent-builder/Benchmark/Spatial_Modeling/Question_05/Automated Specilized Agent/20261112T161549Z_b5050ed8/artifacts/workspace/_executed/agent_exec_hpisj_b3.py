import os, json, pandas as pd, geopandas as gpd, numpy as np
from scipy.spatial.distance import cdist
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']
df=pd.read_csv(os.path.join(D,'pm25_model_validation.csv'))
g=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
# record task state
state={"objective":"Assess evidence in supplied PM2.5 validation table and monitoring locations for prediction beyond sampled sites; distinguish reported agreement from independent validation and geographic generalization.","definitions":{"observational_unit":"monitor site; validation table rows are site-level observed and candidate-predicted annual(?) PM2.5 values (period not specified in table)","target":"prediction at locations beyond sampled sites; transfer beyond monitored locations and geographic domain are distinct"},"method":"Inspect supplied CSV and point GeoPackage; join on stable site_id; compute agreement metrics and spatial coverage/spacing; assess whether data document independent holdout and geographic transfer.","inputs":[{"path":"data/pm25_model_validation.csv","provenance":"user-supplied","date_period_units":"period unspecified; values labeled ug/m3"},{"path":"data/pm25_2024_eligible_monitors.gpkg","provenance":"user-supplied","date_period_units":"2024 in filename; point monitors, EPSG:4326"}],"verified_evidence":[],"completed_operations":[],"unresolved_assumptions":["No documentation supplied for prediction model, training data, holdout design, prediction time/support, or monitor eligibility beyond filenames/fields."],"validation_gates":["Verify site-ID match and observed values","Compute metrics for displayed cases","Check coordinate coverage and geographic clustering","Limit claims to evidence/provenance"],"next_action":"Compute table metrics, joins, distribution, geographic extent and inter-site spacing."}
with open(os.path.join(W,'skill_task_state.json'),'w') as f: json.dump(state,f,indent=2)
# IDs string and join
for x in [df,g]: x['site_id']=x.site_id.astype(str)
m=df.merge(g[['site_id','pm25_ug_m3','latitude','longitude','geometry']],on='site_id',how='left',suffixes=('_table','_gpkg'),indicator=True)
print('matches',m['_merge'].value_counts().to_dict())
print('observed match max abs diff', (m.observed_ug_m3-m.pm25_ug_m3).abs().max())
print('validation all records:')
print(m[['site_id','observed_ug_m3','candidate_prediction_ug_m3','latitude','longitude']].to_string(index=False))
obs=df.observed_ug_m3.values; pred=df.candidate_prediction_ug_m3.values; e=pred-obs
print('metrics n',len(df),'mean obs',obs.mean(),'mean pred',pred.mean(),'bias',e.mean(),'MAE',abs(e).mean(),'RMSE',np.sqrt(np.mean(e**2)),'Pearson r',np.corrcoef(obs,pred)[0,1],'R2 corr^2',np.corrcoef(obs,pred)[0,1]**2)
print('errors',pd.Series(e).describe().to_dict(),'max abs',abs(e).max())
print('monitor counts',len(g),'extent lon lat',g.total_bounds.tolist())
print('site points unique',g.site_id.nunique())
# ID state prefix counts
print('states',g.assign(st=g.site_id.str[:2]).st.value_counts().to_dict())
