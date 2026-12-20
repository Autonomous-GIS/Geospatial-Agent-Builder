import os, geopandas as gpd, pandas as pd, numpy as np, json
W=os.environ['AGENT_WORKSPACE']
p=os.path.join(W,'pm25_idw_sensitivity.gpkg')
g=gpd.read_file(p)
cols=[c for c in g.columns if c.startswith('p') and '_k' in c]
local=[c for c in cols if not c.endswith('_k87')]
vals=g[cols].to_numpy(); lv=g[local].to_numpy()
g['local_setting_range']=np.ptp(lv,axis=1)
g['local_setting_sd']=np.std(lv,axis=1,ddof=1)
g['all_settings_range']=np.ptp(vals,axis=1)
g['all_settings_sd']=np.std(vals,axis=1,ddof=1)
# remove ambiguous former fields
for c in ['setting_range','setting_sd']:
 if c in g: g=g.drop(columns=c)
g.to_file(p,driver='GPKG')
# read back validation
z=gpd.read_file(p); c=pd.read_csv(os.path.join(W,'pm25_idw_sensitivity_cv.csv'))
print('grid reread',z.shape,'CRS',z.crs,'columns',z.columns.tolist())
print('metrics local max/ranges',z.local_setting_range.mean(),z.local_setting_range.median(),z.local_setting_range.quantile(.95),z.local_setting_range.max())
print('settings',len(c),'local',sum(c.neighbors.isin([4,8,12])),'LOO range',c[c.neighbors.isin([4,8,12])][['LOO_MAE','LOO_RMSE']].agg(['min','max']).to_dict())
print('reference mean',z.p2_k8.mean(),'local model means',z[[x for x in local]].mean().min(),z[[x for x in local]].mean().max())
print('validity',z.geometry.notna().all(),z.location_id.is_unique,z[['p2_k8','local_setting_range']].isna().sum().to_dict())