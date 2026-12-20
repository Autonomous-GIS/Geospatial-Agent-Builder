import os,json, pandas as pd, numpy as np, rasterio, geopandas as gpd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
val=pd.read_csv(W/'pm25_2024_monitor_surface_validation.csv')
pts=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg')
tr=gpd.read_file(D/'epa_2024_training_sites.gpkg')
method=pd.read_csv(D/'epa_2024_interpolation_methods.csv')
with rasterio.open(D/'epa_2024_idw_8_neighbors.tif') as r: a=r.read(1,masked=True); profile={k:r.profile[k] for k in ['width','height','crs','transform','nodata']}
print('input network rows',len(pts),'unique IDs',pts.site_id.nunique(),'sum state counts',pts.site_id.str[:2].value_counts().sort_index().to_dict())
print('training',len(tr),'unique',tr.site_id.nunique(),'withheld inputs',len(set(pts.site_id)-set(tr.site_id)),'overlap missing',set(tr.site_id)-set(pts.site_id))
print('input bounds',pts.pm25_ug_m3.min(),pts.pm25_ug_m3.max(),'mean',pts.pm25_ug_m3.mean(),'median',pts.pm25_ug_m3.median())
print('state means',pts.assign(fips=pts.site_id.str[:2]).groupby('fips').pm25_ug_m3.agg(['count','mean','median','min','max']).round(4).to_dict())
h=val[val.role=='withheld'].copy(); err=h.surface_idw8-h.pm25_ug_m3
print('validation artifact rows',len(val),'unique',val.site_id.nunique(),'sample-valid all/train/holdout',val.surface_valid.sum(),val.query("role=='training'").surface_valid.sum(),val.query("role=='withheld'").surface_valid.sum())
print('holdout bias MAE RMSE corr',err.mean(),err.abs().mean(),np.sqrt((err**2).mean()),np.corrcoef(h.pm25_ug_m3,h.surface_idw8)[0,1])
print('nodata points roles',val.loc[~val.surface_valid,'role'].value_counts().to_dict())
print('raster valid cells/count, quantiles',a.count(),np.quantile(a.compressed(),[0,.5,1]).tolist(),'profile',profile)
print('metadata methods\n',method.to_string(index=False))
print('state record saved', (W/'skill_task_state.json').exists(),json.loads((W/'skill_task_state.json').read_text())['validation_gates'])