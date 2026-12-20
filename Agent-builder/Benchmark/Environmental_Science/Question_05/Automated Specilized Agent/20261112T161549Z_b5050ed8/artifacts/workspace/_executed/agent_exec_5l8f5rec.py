import os,json
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(d/'epa_2024_training_sites.gpkg'); te=gpd.read_file(d/'epa_2024_withheld_sites.gpkg')
trp=tr.to_crs(5070); tep=te.to_crs(5070)
from scipy.spatial import cKDTree
D,I=cKDTree(np.c_[trp.geometry.x,trp.geometry.y]).query(np.c_[tep.geometry.x,tep.geometry.y])
with rasterio.open(d/'epa_2024_idw_8_neighbors.tif') as ds:
 arr=ds.read(1,masked=True); extent=(ds.bounds.left,ds.bounds.right,ds.bounds.bottom,ds.bounds.top); res=ds.res
# subgroup stats and ratios
with open(w/'withheld_site_validation.csv') as f: v=pd.read_csv(f)
v['nearest_training_km']=D/1000
for label,mask in [('<=20km',v.nearest_training_km<=20),('>20km',v.nearest_training_km>20)]:
 e=v.loc[mask,'residual_pred_minus_obs']; print(label,'n',len(e),'bias',e.mean(),'mae',e.abs().mean(),'rmse',np.sqrt(np.mean(e**2)))
print('overprediction',int((v.residual_pred_minus_obs>0).sum()),'underprediction',int((v.residual_pred_minus_obs<0).sum()),'abs error >1',int((v.abs_error>1).sum()))
print('fraction errors within 0.5',float((v.abs_error<=.5).mean()),'within 1',float((v.abs_error<=1).mean()))
print('heldout extrema relative training',te.pm25_ug_m3.min(),te.pm25_ug_m3.max(),tr.pm25_ug_m3.min(),tr.pm25_ug_m3.max())
print('res',v.residual_pred_minus_obs.describe().to_dict())
# map
fig,ax=plt.subplots(figsize=(9,8))
masked=np.ma.masked_equal(np.asarray(arr.filled(-9999)), -9999)
im=ax.imshow(masked,extent=extent,origin='upper',cmap='viridis',interpolation='nearest')
trp.plot(ax=ax,markersize=12,color='white',edgecolor='black',linewidth=.35,label='Training sites (n=69)',zorder=3)
# withhold marker sized by error magnitude
sc=ax.scatter(tep.geometry.x,tep.geometry.y,c=v.abs_error,s=55,cmap='magma',edgecolor='black',linewidth=.5,label='Withheld sites (n=18)',zorder=4)
cb=fig.colorbar(im,ax=ax,shrink=.76);cb.set_label('IDW predicted annual PM2.5 (µg/m³)')
cb2=fig.colorbar(sc,ax=ax,shrink=.76,pad=.10);cb2.set_label('Withheld-site absolute error (µg/m³)')
ax.set_title('2024 IDW (8 neighbors) surface and monitoring-site validation')
ax.set_xlabel('EPSG:5070 easting (m)');ax.set_ylabel('EPSG:5070 northing (m)');ax.legend(loc='lower left',fontsize=8)
fig.tight_layout(); p=w/'pm25_withheld_coverage.png';fig.savefig(p,dpi=180);plt.close(fig)
# update validation csv distances with consistent final values
v.to_csv(w/'withheld_site_validation.csv',index=False)
state=json.loads((w/'skill_task_state.json').read_text())
state['verified_evidence']=[
 {'source':'epa_2024_interpolation_methods.csv','finding':'8-neighbor IDW, power 2, 69 training sites, 18 withheld; units µg/m³; described as screening interpolation over training-site convex hull.'},
 {'source':'training/withheld GPKG','finding':'69 and 18 point sites, EPSG:4326, unique site IDs and no ID overlap; 2024 PM2.5 attributes. All withheld sites within projected training convex hull.'},
 {'source':'IDW raster','finding':'EPSG:5070, Float32, 254x268, 2,260.7 m square cells, nodata -9999, AREA_OR_POINT=Area. All 18 heldout point locations returned valid cell values.'},
 {'artifact':'withheld_site_validation.csv','finding':'Cell predictions and observed values paired at 18 heldout sites; metrics computed.'}
]
state['completed_operations']=[
 'Transformed points to EPSG:5070 and extracted raster value in containing cell at each heldout location.',
 'Computed site-level heldout bias, MAE, RMSE, R², correlation, errors, nearest-training distances and convex-hull membership.',
 'Compared heldout metrics to constant training-mean baseline and generated spatial coverage/error map.'
]
state['unresolved_assumptions']=[
 'Input attributes identify annual 2024 PM2.5 but do not expose monitor temporal completeness, QA flags, or integration details; comparability follows provided metadata.',
 'The supplied split is disjoint by site ID, but its selection procedure and spatial blocking are undocumented; cannot treat results as a formal spatial-transfer validation.',
 'Raster extraction uses the containing 2.26-km cell; point-to-cell support mismatch and within-cell variation remain.'
]
state['validation_gates']=[
 'All 18 heldout sites have valid raster values; no missing test comparisons.',
 'Training and heldout identifiers are unique and disjoint.',
 'Prediction vs measurement metrics and baseline are computed; no independent external site/time validation or spatially blocked validation supplied.'
]
state['next_action']='Report conditional site-level performance and spatial support limitations; do not generalize beyond monitored setting/training convex hull.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('created',p,'bytes',p.stat().st_size)
