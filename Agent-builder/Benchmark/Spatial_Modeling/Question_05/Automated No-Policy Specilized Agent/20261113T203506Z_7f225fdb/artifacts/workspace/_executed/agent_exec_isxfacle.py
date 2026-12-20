import os, geopandas as gpd, pandas as pd, numpy as np
from scipy.stats import pearsonr, spearmanr
D=os.environ['AGENT_DATA_DIR']; v=pd.read_csv(os.path.join(D,'pm25_model_validation.csv')); m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg'))
x=v.observed_ug_m3.to_numpy(); y=v.candidate_prediction_ug_m3.to_numpy(); e=y-x
print('validation N',len(v),'monitor N',len(m),'match',v.site_id.astype(str).isin(m.site_id).sum(),'unique',v.site_id.nunique())
print('metrics',{'bias_pred_minus_obs':e.mean(),'MAE':np.abs(e).mean(),'RMSE':np.sqrt(np.mean(e**2)),'correlation':pearsonr(x,y),'R2_obs_pred':1-np.sum(e**2)/np.sum((x-x.mean())**2),'meanobs':x.mean(),'meanpred':y.mean(),'rangeobs':(x.min(),x.max()),'rangepred':(y.min(),y.max()),'errors':(e.min(),e.max()),'within1':np.mean(np.abs(e)<=1)})
print('matched monitor difference obs',np.max(np.abs(v.merge(m, on='site_id', suffixes=('_val','_mon')).observed_ug_m3 - v.merge(m,on='site_id',suffixes=('_val','_mon')).pm25_ug_m3)))
matched=v.merge(m[['site_id','latitude','longitude']],on='site_id',how='left')
print('matched sites geographic',matched[['site_id','latitude','longitude']].to_string(index=False))
print('bounds all',m.total_bounds,'matched',[matched.longitude.min(),matched.latitude.min(),matched.longitude.max(),matched.latitude.max()])
print('states monitors',m.site_id.astype(str).str[:2].value_counts().sort_index().to_dict())
print('states validation',v.site_id.astype(str).str[:2].value_counts().sort_index().to_dict())
print('unmatched counts', (~v.site_id.astype(str).isin(m.site_id)).sum())
print('matched differences observed val to monitor', (v.merge(m,on='site_id').observed_ug_m3-v.merge(m,on='site_id').pm25_ug_m3).describe().to_dict())
