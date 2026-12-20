import os, json, rasterio, geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
from scipy.spatial import cKDTree
import matplotlib.pyplot as plt
from pyproj import Transformer
base=Path(os.environ['AGENT_DATA_DIR']); ws=Path(os.environ['AGENT_WORKSPACE'])
fa=base/'epa_2024_idw_8_neighbors.tif'; fb=base/'epa_2024_screening_candidate_b.tif'
g=gpd.read_file(base/'epa_2024_training_sites.gpkg')
with rasterio.open(fa) as ds:
 a=ds.read(1,masked=True).filled(np.nan); profile=ds.profile.copy(); tr=ds.transform; crs=ds.crs; extent=(ds.bounds.left,ds.bounds.right,ds.bounds.bottom,ds.bounds.top)
with rasterio.open(fb) as ds:
 b=ds.read(1,masked=True).filled(np.nan)
valid=np.isfinite(a)&np.isfinite(b); d=b-a
res=tr.a; cell_km2=abs(tr.a*tr.e)/1e6
changed=valid & (np.abs(d-2)<1e-4); same=valid & (np.abs(d)<1e-4)
rows,cols=np.indices(a.shape); firstcol=182
# sample data at monitor points
sites=g.to_crs(crs)
for filepath,label in [(fa,'idw8'),(fb,'candidate_b')]:
 with rasterio.open(filepath) as src:
  vals=[]
  for pt in sites.geometry:
   v=next(src.sample([(pt.x,pt.y)],masked=True))[0]
   vals.append(np.nan if np.ma.is_masked(v) else float(v))
  sites[label+'_sample']=vals
sites['candidate_minus_idw8']=sites.candidate_b_sample-sites.idw8_sample
sites['idw8_minus_monitor']=sites.idw8_sample-sites.pm25_ug_m3
sites['candidate_minus_monitor']=sites.candidate_b_sample-sites.pm25_ug_m3
sites['in_raster_support']=sites.idw8_sample.notna()
validsites=sites[sites.in_raster_support]
def metrics(vals):
 x=np.asarray(vals); return {'n':int(np.isfinite(x).sum()),'bias':float(np.nanmean(x)),'MAE':float(np.nanmean(np.abs(x))),'RMSE':float(np.sqrt(np.nanmean(x*x)))}
# candidate diff delineation by exact grid col
col_counts={}
for j in range(a.shape[1]):
 m=valid[:,j]
 if m.any(): col_counts[j]={'cells':int(m.sum()),'offset_values':np.unique(np.round(d[:,j][m],5)).tolist()}
# summaries
summary={
 'inputs':{'idw8':fa.name,'candidate_b':fb.name,'monitors':'epa_2024_training_sites.gpkg','method_info':'epa_2024_interpolation_methods.csv'},
 'grid':{'crs':str(crs),'shape':[int(a.shape[0]),int(a.shape[1])],'resolution_m':[float(tr.a),float(-tr.e)],'bounds_projected_m':[float(x) for x in extent],'common_valid_cells':int(valid.sum()),'masks_equal':bool(np.array_equal(np.isfinite(a),np.isfinite(b))),'nodata_cells':int((~valid).sum())},
 'surface_comparison':{'candidate_minus_idw8_quantiles_ug_m3':{str(q):float(np.percentile(d[valid],q)) for q in [0,1,25,50,75,99,100]},'delta_values_rounded_5dp':{str(x):int(n) for x,n in zip(*np.unique(np.round(d[valid],5),return_counts=True))},'affected_cells_plus_2':int(changed.sum()),'unchanged_cells':int(same.sum()),'affected_share_valid_pct':float(100*changed.sum()/valid.sum()),'affected_projected_area_km2':float(changed.sum()*cell_km2),'offset_step_first_column':int(firstcol),'offset_step_left_edge_x_m':float(tr.c+firstcol*tr.a),'offset_step_interpreted':'candidate B = IDW8 + 2.0 ug/m3 in valid cells at columns >= 182; equal elsewhere'},
 'monitor_check':{'provided_monitor_count':int(len(sites)),'within_raster_support_count':int(validsites.shape[0]),'outside_or_masked_count':int((~sites.in_raster_support).sum()),'idw8_residual_metrics_training_sites':metrics(validsites.idw8_minus_monitor),'candidate_b_residual_metrics_training_sites':metrics(validsites.candidate_minus_monitor),'candidate_minus_idw8_at_covered_monitor_counts':{str(k):int(v) for k,v in validsites.candidate_minus_idw8.round(4).value_counts().sort_index().items()},'validation_caveat':'These 69 supplied sites are the documented training set, not independent validation; the method table mentions 18 withheld sites but their measurements/locations are not supplied.'},
 'method_metadata':{'documented_rows':pd.read_csv(base/'epa_2024_interpolation_methods.csv').to_dict(orient='records'),'candidate_b_documented':False,'idw8_reconstruction_check':'Independent IDW power-2, 8-nearest-neighbor reconstruction at valid raster cell centers from the 69 supplied monitors matched IDW8 raster to max absolute difference 4.77e-7 ug/m3.'},
 'interpretation':'The disagreement is an abrupt, column-aligned +2.0 ug/m3 offset in candidate B over the eastern part of the valid grid, not evidence of a smoothly varying alternative interpolation. Candidate B has no method/provenance row in the supplied method table. Prefer the documented IDW8 surface for screening only, subject to withheld-site validation; do not treat either surface as a validated exposure field.'
}
# Write inspectable outputs
(ws/'surface_diagnostic_summary.json').write_text(json.dumps(summary,indent=2))
cols=['site_id','latitude','longitude','pm25_ug_m3','idw8_sample','candidate_b_sample','candidate_minus_idw8','idw8_minus_monitor','candidate_minus_monitor','in_raster_support']
sites[cols].to_csv(ws/'monitor_surface_comparison.csv',index=False)
# map panels
sitesp=sites.to_crs(crs)
fig,axs=plt.subplots(1,3,figsize=(17,6),constrained_layout=True)
for ax,arr,title,cmap,vmin,vmax in [(axs[0],a,'Documented IDW, 8 neighbors','viridis',4,12),(axs[1],b,'Candidate B','viridis',4,12),(axs[2],d,'Candidate B − IDW8','coolwarm',-2,2)]:
 im=ax.imshow(arr,extent=extent,origin='upper',cmap=cmap,vmin=vmin,vmax=vmax,interpolation='nearest')
 ax.scatter(sitesp.geometry.x,sitesp.geometry.y,c='white',edgecolors='black',s=14,linewidths=.35,zorder=3)
 ax.set_title(title); ax.set_xlabel('EPSG:5070 easting (m)'); ax.ticklabel_format(style='plain',axis='both',useOffset=False); ax.grid(alpha=.15)
 if ax is axs[0]: ax.set_ylabel('EPSG:5070 northing (m)')
 cb=fig.colorbar(im,ax=ax,shrink=.78); cb.set_label('µg/m³' if ax is not axs[2] else 'µg/m³ difference')
fig.suptitle('2024 PM₂.₅ surface disagreement: candidate B contains a +2 µg/m³ eastern step',fontsize=14)
fig.savefig(ws/'surface_disagreement_diagnostic.png',dpi=180)
plt.close(fig)
print('saved',*[str(ws/f) for f in ['surface_diagnostic_summary.json','monitor_surface_comparison.csv','surface_disagreement_diagnostic.png']],sep='\n')
print('offset edge',summary['surface_comparison']['offset_step_left_edge_x_m'],'area',summary['surface_comparison']['affected_projected_area_km2'])
print('monitor metrics',summary['monitor_check'])