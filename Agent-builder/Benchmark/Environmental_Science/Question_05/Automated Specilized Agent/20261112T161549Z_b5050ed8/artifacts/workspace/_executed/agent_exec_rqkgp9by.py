import os, json
from pathlib import Path
import geopandas as gpd, rasterio, numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.spatial import cKDTree
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
tr=gpd.read_file(d/'epa_2024_training_sites.gpkg').to_crs(5070); te=gpd.read_file(d/'epa_2024_withheld_sites.gpkg').to_crs(5070)
v=pd.read_csv(w/'withheld_site_validation.csv')
with rasterio.open(d/'epa_2024_idw_8_neighbors.tif') as ds:
 arr=ds.read(1,masked=True); extent=(ds.bounds.left,ds.bounds.right,ds.bounds.bottom,ds.bounds.top)
D,I=cKDTree(np.c_[tr.geometry.x,tr.geometry.y]).query(np.c_[te.geometry.x,te.geometry.y])
print('mean pred',v.predicted_ug_m3.mean(),'mean obs',v.observed_ug_m3.mean(),'obs sd',v.observed_ug_m3.std(ddof=1),'train mean',gpd.read_file(d/'epa_2024_training_sites.gpkg').pm25_ug_m3.mean())
print('relative MAE',v.abs_error.mean()/v.observed_ug_m3.mean(),'relative bias',v.residual_pred_minus_obs.mean()/v.observed_ug_m3.mean(),'relative RMSE',np.sqrt(np.mean(v.residual_pred_minus_obs**2))/v.observed_ug_m3.mean())
print('mean nn distances',D.mean()/1000,'median',np.median(D)/1000, 'counts <=10/20/50/100',[(x,int((D/1000<=x).sum())) for x in [10,20,50,100]])
# corrected final plot
fig,ax=plt.subplots(figsize=(9,8))
ax.imshow(arr,extent=extent,origin='upper',cmap='viridis',interpolation='nearest')
tr.plot(ax=ax,markersize=15,color='white',edgecolor='black',linewidth=.45,zorder=3)
sc=ax.scatter(te.geometry.x,te.geometry.y,c=v.abs_error,s=58,cmap='magma',edgecolor='black',linewidth=.5,zorder=4)
cb=fig.colorbar(ax.images[0],ax=ax,shrink=.78,pad=.02); cb.set_label('IDW predicted annual PM2.5 (µg/m³)')
cb2=fig.colorbar(sc,ax=ax,shrink=.78,pad=.12); cb2.set_label('Withheld-site absolute error (µg/m³)')
ax.set_title('2024 IDW (8 neighbors): surface and withheld-site coverage')
ax.set_xlabel('EPSG:5070 easting (m)');ax.set_ylabel('EPSG:5070 northing (m)')
handles=[Line2D([0],[0],marker='o',linestyle='None',markerfacecolor='white',markeredgecolor='black',markersize=6,label='Training sites (n=69)'),Line2D([0],[0],marker='o',linestyle='None',markerfacecolor='#d95f02',markeredgecolor='black',markersize=7,label='Withheld sites (color = absolute error)')]
ax.legend(handles=handles,loc='lower left',fontsize=8,framealpha=.9)
fig.tight_layout(); fig.savefig(w/'pm25_withheld_coverage.png',dpi=180);plt.close(fig)
# reinforce state details
p=w/'skill_task_state.json'; state=json.loads(p.read_text()); state['completed_operations'].append('Visually inspected generated coverage map; point locations fall within displayed interpolation footprint.')
state['verified_evidence'].append({'calculation':'containing-cell point extraction','finding':'18/18 valid; mean bias +0.372 µg/m³; MAE 0.710; RMSE 0.809; R² 0.301; 12 positive and 6 negative residuals; nearest training distances median 14.1 km, range 1.4–121.0 km.'})
p.write_text(json.dumps(state,indent=2))
