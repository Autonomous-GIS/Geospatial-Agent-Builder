import geopandas as gpd, os, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from sklearn.metrics import mean_absolute_error, mean_squared_error
base=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(base,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(base,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
xy=np.array([(p.x,p.y) for p in a.geometry]); mx=np.array([(p.x,p.y) for p in m.geometry])
lat0=np.deg2rad(np.mean(xy[:,1])); scale=np.array([111.195*np.cos(lat0),111.195]); coords=xy*scale; mcoords=mx*scale
tr=cKDTree(coords); nn_dist,nn_idx=tr.query(coords,k=2); print('grid nearest distance km pcts',np.percentile(nn_dist[:,1],[0,10,25,50,75,90,100]))
md,mi=tr.query(mcoords,k=1); print('monitor nearest distance km',np.percentile(md,[0,10,25,50,75,90,95,100]))
ca=a.predicted_ug_m3.to_numpy()[mi]; cb=b.predicted_ug_m3.to_numpy()[mi]; obs=m.pm25_ug_m3.to_numpy(); delt=cb-ca
imp=delt!=0
print('monitor assigned to changed nodes',imp.sum(),'unchanged',(~imp).sum(),'dist med affected/unaffected',np.median(md[imp]),np.median(md[~imp]))
def metrics(yhat, yy):
 e=yhat-yy
 return {'n':len(e),'bias':np.mean(e),'MAE':np.mean(np.abs(e)),'RMSE':np.sqrt(np.mean(e**2)),'corr':np.corrcoef(yhat,yy)[0,1], 'within 1':np.mean(np.abs(e)<=1)}
for nm,sel in [('all',np.ones(len(obs),bool)),('affected nearest',imp),('unaffected nearest',~imp),('near <=20 km',md<=20),('far >20 km',md>20)]:
 print(nm,'A',metrics(ca[sel],obs[sel]),'B',metrics(cb[sel],obs[sel]),'delta_mean',np.mean(delt[sel]) if sel.any() else None,'n assigned changed',imp[sel].sum())
# monitor detailed rows nearest point
res=pd.DataFrame({'site_id':m.site_id,'observed':obs,'nearest_location_id':a.location_id.iloc[mi].values,'distance_km':md,'A':ca,'B':cb,'B_minus_A':delt,'A_error':ca-obs,'B_error':cb-obs})
print('largest candidate validation absolute error differences')
print(res.sort_values('B_minus_A',ascending=False).head(20).to_string(index=False))
# nearest monitor to changed nodes and overall monitor coverage distances
changed=np.where(b.predicted_ug_m3.to_numpy()!=a.predicted_ug_m3.to_numpy())[0]
# nearest distances at monitor assigned location changed share
# pairwise direct monitor-to-change nodes
ct=cKDTree(coords[changed]); dchange,_=ct.query(mcoords,k=1)
print('monitor nearest changed point distance km percentiles',np.percentile(dchange,[0,25,50,75,90,100]),'monitors within 10/20/30km',[(r,int((dchange<=r).sum())) for r in [10,20,30]])
print('changed nodes nearest monitor distances')
trm=cKDTree(mcoords); dcm,_=trm.query(coords[changed],k=1)
print(np.percentile(dcm,[0,25,50,75,90,100]),'within 10/20/30',[(r,int((dcm<=r).sum())) for r in [10,20,30]])