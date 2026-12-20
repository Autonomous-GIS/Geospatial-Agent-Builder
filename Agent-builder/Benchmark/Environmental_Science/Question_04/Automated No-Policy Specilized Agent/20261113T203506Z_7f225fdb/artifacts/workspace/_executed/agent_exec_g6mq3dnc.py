import os, rasterio, numpy as np, pandas as pd, geopandas as gpd
from rasterio.sample import sample_gen
D=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
g=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg')).to_crs(5070)
rasters={}
for fn in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
 with rasterio.open(os.path.join(D,fn)) as r:
  a=r.read(1,masked=True).filled(np.nan);rasters[fn]=a
  print(fn,'valid',np.isfinite(a).sum(),'range',np.nanmin(a),np.nanmax(a),'mean',np.nanmean(a),'std',np.nanstd(a),'quantiles',np.nanquantile(a,[0,.05,.25,.5,.75,.95,1]))
a,b=rasters.values(); mask=np.isfinite(a)&np.isfinite(b); diff=b-a
print('overlap',mask.sum(),'diff summary',np.nanquantile(diff[mask],[0,.01,.05,.25,.5,.75,.95,.99,1]),'abs mean',np.mean(abs(diff[mask])),'abs p95',np.quantile(abs(diff[mask]),.95),'correlation',np.corrcoef(a[mask],b[mask])[0,1])
# where largest local disagreements
for q in [0.5,0.75,0.9,0.95,0.99]: print('fraction absdiff >',q,'threshold',np.quantile(abs(diff[mask]),q))
for fn in ['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']:
 with rasterio.open(os.path.join(D,fn)) as r:
  vals=np.array([v[0] for v in r.sample([(p.x,p.y) for p in g.geometry], masked=True)])
  vals=np.where(vals==-9999,np.nan,vals)
  print('\n',fn,'site coverage',np.isfinite(vals).sum(),'RMSE observed(training resub)',np.sqrt(np.nanmean((vals-g.pm25_ug_m3.to_numpy())**2)),'bias',np.nanmean(vals-g.pm25_ug_m3.to_numpy()),'corr',np.corrcoef(vals,g.pm25_ug_m3)[0,1])
  print(pd.DataFrame({'site':g.site_id,'obs':g.pm25_ug_m3,'pred':vals,'err':vals-g.pm25_ug_m3,'x':g.geometry.x,'y':g.geometry.y}).sort_values('err',key=abs).tail(8).to_string(index=False))