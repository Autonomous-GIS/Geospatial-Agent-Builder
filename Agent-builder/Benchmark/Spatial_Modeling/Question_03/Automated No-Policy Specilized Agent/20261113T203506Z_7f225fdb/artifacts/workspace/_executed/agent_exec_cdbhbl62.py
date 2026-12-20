import os, geopandas as gpd, numpy as np, pandas as pd, matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.ticker import FuncFormatter, MultipleLocator
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
m=gpd.read_file(data/'pm25_2024_eligible_monitors.gpkg'); grid=gpd.read_file(data/'pm25_screen_grid.gpkg')
m_m=m.to_crs(5070); gm=grid.to_crs(5070)
from scipy.spatial import cKDTree
xy_m=np.c_[m_m.geometry.x,m_m.geometry.y]; xy_g=np.c_[gm.geometry.x,gm.geometry.y]; y=m.pm25_ug_m3.to_numpy()
tree=cKDTree(xy_m)
for k,p,col in [(8,2,'pm25_screen_ug_m3'),(4,2,'idw_k4_p2'),(12,2,'idw_k12_p2'),(8,1,'idw_k8_p1')]:
 d,ii=tree.query(xy_g,k=k); w=1/np.maximum(d,1e-9)**p; grid[col]=(w*y[ii]).sum(axis=1)/w.sum(axis=1)
grid['nearest_monitor_km']=tree.query(xy_g,k=1)[0]/1000
# save geospatial artifacts
out=ws/'pm25_2024_screening_estimates.gpkg'
if out.exists(): out.unlink()
grid.to_file(out,layer='grid_idw_estimates',driver='GPKG')
m.to_file(out,layer='monitor_observations',driver='GPKG',mode='a')
# Plot
fig,ax=plt.subplots(figsize=(10.4,7.6))
sc=ax.scatter(grid.geometry.x,grid.geometry.y,c=grid.pm25_screen_ug_m3,cmap='YlOrRd',vmin=4,vmax=9.5,s=100,marker='s',edgecolors='#5b3a29',linewidths=.35,zorder=2)
ax.scatter(m.geometry.x,m.geometry.y,marker='^',s=31,facecolors='#255c85',edgecolors='white',linewidths=.6,label='Eligible monitor (observed)',zorder=3)
# Label only the two highest estimate locations
rank=grid.sort_values('pm25_screen_ug_m3',ascending=False).head(2)
for _,r in rank.iterrows():
 ax.annotate(f"{r.location_id}: {r.pm25_screen_ug_m3:.1f}", (r.geometry.x,r.geometry.y),xytext=(7,7),textcoords='offset points',fontsize=8,weight='bold',color='#39220e',bbox=dict(boxstyle='round,pad=.2',fc='white',ec='none',alpha=.82),zorder=4)
ax.set_xlim(-80.6,-73.55); ax.set_ylim(39.25,44.55); ax.set_aspect(1/np.cos(np.deg2rad(41.9)))
ax.xaxis.set_major_locator(MultipleLocator(1)); ax.yaxis.set_major_locator(MultipleLocator(1))
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{abs(x):.0f}°W')); ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:f'{y:.0f}°N'))
ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude')
ax.grid(color='gray',alpha=.25,linewidth=.5)
cb=fig.colorbar(sc,ax=ax,pad=.02,shrink=.85); cb.set_label('Estimated PM2.5 (µg/m³)')
ax.legend(loc='upper right',frameon=True,fontsize=8)
ax.set_title('2024 PM2.5 variation — screening estimates',loc='left',fontsize=15,weight='bold',pad=14)
fig.text(.125,.035,'IDW (power 2, 8 nearest monitors) estimated at supplied grid points; color squares are estimates, triangles are monitor observations.\nNo continuous surface or values outside the supplied grid are implied. Supplied point coverage only; no study-region boundary provided.',fontsize=8.5,color='#444')
fig.tight_layout(rect=(0,.09,1,1))
png=ws/'pm25_2024_screening_map.png'; fig.savefig(png,dpi=220,bbox_inches='tight'); plt.close(fig)
# sensitivity checks and robust high-area cells
v=grid[['pm25_screen_ug_m3','idw_k4_p2','idw_k12_p2','idw_k8_p1']]
cor=v.corr().round(3)
top10={c:set(grid.nlargest(17,c).location_id) for c in v.columns}
inter=set.intersection(*top10.values())
print('saved',png,out)
print('pair correlations\n',cor.to_string())
print('common top ~10% locations',len(inter),sorted(inter))
print('top estimate coords and nearest monitor')
for _,r in grid.nlargest(5,'pm25_screen_ug_m3').iterrows(): print(r.location_id,round(r.pm25_screen_ug_m3,2),round(r.geometry.x,3),round(r.geometry.y,3),round(r.nearest_monitor_km,1))
print('distinct neighbors top sensitivity maps and min/max')
for c in v.columns: print(c,round(grid[c].min(),2),round(grid[c].max(),2),grid.nlargest(5,c).location_id.tolist())
