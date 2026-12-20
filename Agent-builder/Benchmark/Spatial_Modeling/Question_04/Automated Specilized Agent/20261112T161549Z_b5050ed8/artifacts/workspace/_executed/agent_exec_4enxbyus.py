import os, json, numpy as np, pandas as pd, geopandas as gpd, matplotlib.pyplot as plt
from scipy.spatial import cKDTree
base=os.environ['AGENT_DATA_DIR']; out=os.environ['AGENT_WORKSPACE']
a=gpd.read_file(os.path.join(base,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(base,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
# align stable IDs and coordinates; source sanity checks
assert a.location_id.is_unique and b.location_id.is_unique and m.site_id.is_unique
assert a.crs == b.crs == m.crs
assert a.location_id.tolist()==b.location_id.tolist()
assert a.geometry.equals(b.geometry)
assert np.isfinite(a.predicted_ug_m3).all() and np.isfinite(b.predicted_ug_m3).all() and np.isfinite(m.pm25_ug_m3).all()
assert np.max(np.abs(m.latitude.to_numpy()-np.array([p.y for p in m.geometry])))<1e-5
assert np.max(np.abs(m.longitude.to_numpy()-np.array([p.x for p in m.geometry])))<1e-5
# great-circle distance util
R=6371.0088
def hav(lon1,lat1,lon2,lat2):
 lon1,lat1,lon2,lat2=map(np.deg2rad,[lon1,lat1,lon2,lat2]); dl=lon2-lon1; dp=lat2-lat1
 h=np.sin(dp/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin(dl/2)**2
 return R*2*np.arcsin(np.sqrt(h))
xy=np.c_[[p.x for p in a.geometry],[p.y for p in a.geometry]]; mx=np.c_[[p.x for p in m.geometry],[p.y for p in m.geometry]]
D=hav(mx[:,0,None],mx[:,1,None],xy[None,:,0],xy[None,:,1]); ix=D.argmin(axis=1); md=D[np.arange(len(m)),ix]
# nearest-neighbor distances among product locations
Dnn=hav(xy[:,0,None],xy[:,1,None],xy[None,:,0],xy[None,:,1]); np.fill_diagonal(Dnn,np.inf); grid_nn=Dnn.min(axis=1)
pa=a.predicted_ug_m3.to_numpy(); pb=b.predicted_ug_m3.to_numpy(); delta=pb-pa; obs=m.pm25_ug_m3.to_numpy(); assigned_delta=delta[ix]

def metrics(pred, mask=None):
 if mask is None: mask=np.ones(len(obs),dtype=bool)
 e=pred[mask]-obs[mask]
 return {'n':int(mask.sum()),'bias':float(e.mean()),'mae':float(np.abs(e).mean()),'rmse':float(np.sqrt(np.mean(e**2))),'correlation':float(np.corrcoef(pred[mask],obs[mask])[0,1]),'within_1_ug_m3':float(np.mean(np.abs(e)<=1))}
sel=assigned_delta>0
npa=pa[ix]; npb=pb[ix]
# IDW 4 neighbors, inverse-square in local metric as a sensitivity, not primary truth
lat0=np.deg2rad(float(np.mean(xy[:,1]))); scale=np.array([111.195*np.cos(lat0),111.195]); q=xy*scale; qm=mx*scale
qdist=np.linalg.norm(qm[:,None,:]-q[None,:,:],axis=2); near4=np.argsort(qdist,axis=1)[:,:4]; d4=np.take_along_axis(qdist,near4,axis=1); w=1/np.maximum(d4,1e-6)**2; w/=w.sum(axis=1,keepdims=True)
idwa=(pa[near4]*w).sum(axis=1); idwb=(pb[near4]*w).sum(axis=1)
# save point comparison and matched monitor diagnostics
pc=pd.DataFrame({'location_id':a.location_id,'longitude':xy[:,0],'latitude':xy[:,1],'candidate_a_ug_m3':pa,'candidate_b_ug_m3':pb,'b_minus_a_ug_m3':delta})
pc.to_csv(os.path.join(out,'pm25_candidate_point_differences.csv'),index=False)
mm=pd.DataFrame({'site_id':m.site_id,'longitude':mx[:,0],'latitude':mx[:,1],'observed_2024_file_ug_m3':obs,'nearest_location_id':a.location_id.iloc[ix].to_numpy(),'nearest_distance_km':md,'nearest_candidate_a_ug_m3':npa,'nearest_candidate_b_ug_m3':npb,'nearest_b_minus_a_ug_m3':assigned_delta,'nearest_a_error_ug_m3':npa-obs,'nearest_b_error_ug_m3':npb-obs,'idw4_a_ug_m3':idwa,'idw4_b_ug_m3':idwb})
mm.to_csv(os.path.join(out,'pm25_monitor_nearest_comparison.csv'),index=False)
# summary metrics
summary={
 'units':'ug/m3 (as indicated by field names)',
 'source_files':{'candidate_a':'pm25_candidate_a.gpkg','candidate_b':'pm25_candidate_b.gpkg','monitor_comparator':'pm25_2024_eligible_monitors.gpkg'},
 'product_points':int(len(a)),'monitor_sites':int(len(m)),
 'candidate_point_difference':{'changed_count':int((np.abs(delta)>1e-9).sum()),'identical_count':int((np.abs(delta)<=1e-9).sum()),'changed_fraction':float(np.mean(np.abs(delta)>1e-9),'mean_b_minus_a':float(delta.mean()),'median_b_minus_a':float(np.median(delta)),'min':float(delta.min()),'max':float(delta.max()),'changed_bounds_lon_lat':[float(x) for x in a.loc[np.abs(delta)>1e-9].total_bounds]},
 'monitor_to_nearest_product_distance_km':{'median':float(np.median(md)),'min':float(md.min()),'max':float(md.max()),'p90':float(np.percentile(md,90))},
 'candidate_nearest_neighbor_spacing_km':{'median':float(np.median(grid_nn)),'min':float(grid_nn.min()),'max':float(grid_nn.max())},
 'nearest_node_monitor_metrics':{'all_a':metrics(npa),'all_b':metrics(npb),'nearest_node_in_disagreement_zone_n':int(sel.sum()),'disagreement_a':metrics(npa,sel),'disagreement_b':metrics(npb,sel),'nearest_node_outside_disagreement_n':int((~sel).sum()),'outside_a':metrics(npa,~sel),'outside_b':metrics(npb,~sel)},
 'idw4_inverse_square_sensitivity':{'a':metrics(idwa),'b':metrics(idwb)},
 'source_quality_checks':{'IDs_unique':True,'candidate_IDs_and_order_match':True,'candidate_geometries_match':True,'CRS':'EPSG:4326','coordinates_consistent_with_monitor_lat_lon':True,'finite_values':True}
}
# include pretty values to output JSON
with open(os.path.join(out,'pm25_disagreement_summary.json'),'w') as f: json.dump(summary,f,indent=2)
# Plot: differences, nearest-monitor error surfaces as point diagnostics
fig,axs=plt.subplots(1,3,figsize=(15,5),constrained_layout=True)
# overall product coverage, colored delta
sc=axs[0].scatter(xy[:,0],xy[:,1],c=delta,cmap='coolwarm',vmin=-2,vmax=2,s=27,edgecolors='black',linewidths=.25)
axs[0].scatter(mx[:,0],mx[:,1],s=9,c='black',alpha=.45,label='2024 monitor sites')
axs[0].set_title('Pointwise disagreement: candidate B − A'); axs[0].set_xlabel('Longitude'); axs[0].set_ylabel('Latitude'); axs[0].legend(loc='lower left',fontsize=8)
fig.colorbar(sc,ax=axs[0],label='B − A (µg/m³)')
# nearest match residuals, use shared diverging scale
lim=max(np.max(np.abs(npa-obs)),np.max(np.abs(npb-obs)))
for ax,pred,title in [(axs[1],npa,'A − observed'),(axs[2],npb,'B − observed')]:
 err=pred-obs
 sc2=ax.scatter(mx[:,0],mx[:,1],c=err,cmap='RdBu_r',vmin=-lim,vmax=lim,s=35,edgecolors='black',linewidths=.2)
 ax.set_title(f'Nearest-point residual: {title}'); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude')
fig.colorbar(sc2,ax=axs[1:],label='Prediction − observed (µg/m³)',shrink=.83)
for ax in axs:
 ax.grid(alpha=.2); ax.set_aspect(1/np.cos(np.deg2rad(42)),adjustable='box')
fig.suptitle('PM₂.₅ screening products — point comparison and monitor check',fontsize=14)
fig.savefig(os.path.join(out,'pm25_disagreement_diagnostic.png'),dpi=180)
plt.close(fig)
# inspect concise summary
print(json.dumps({'diff':summary['candidate_point_difference'],'dist':summary['monitor_to_nearest_product_distance_km'],'spacing':summary['candidate_nearest_neighbor_spacing_km'],'nearest':summary['nearest_node_monitor_metrics'],'idw4':summary['idw4_inverse_square_sensitivity'],'files':['pm25_candidate_point_differences.csv','pm25_monitor_nearest_comparison.csv','pm25_disagreement_summary.json','pm25_disagreement_diagnostic.png']},indent=2))