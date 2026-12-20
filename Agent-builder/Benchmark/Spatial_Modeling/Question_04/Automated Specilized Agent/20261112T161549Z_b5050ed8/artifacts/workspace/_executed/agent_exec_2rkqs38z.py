import geopandas as gpd, os, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
base=os.environ['AGENT_DATA_DIR']; a=gpd.read_file(os.path.join(base,'pm25_candidate_a.gpkg')); b=gpd.read_file(os.path.join(base,'pm25_candidate_b.gpkg')); m=gpd.read_file(os.path.join(base,'pm25_2024_eligible_monitors.gpkg'))
xy=np.c_[[p.x for p in a.geometry],[p.y for p in a.geometry]]; mx=np.c_[[p.x for p in m.geometry],[p.y for p in m.geometry]]
lat0=np.deg2rad(np.mean(xy[:,1])); scale=np.array([111.195*np.cos(lat0),111.195]); q=xy*scale; qm=mx*scale
tr=cKDTree(q); d,ix=tr.query(qm,k=1)
# exact haversine distance to assigned point (km)
def hav(lon1,lat1,lon2,lat2):
 lon1,lat1,lon2,lat2=map(np.deg2rad,[lon1,lat1,lon2,lat2]); dl=lon2-lon1; dp=lat2-lat1
 h=np.sin(dp/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin(dl/2)**2
 return 6371.0088*2*np.arcsin(np.sqrt(h))
exact=hav(mx[:,0],mx[:,1],xy[ix,0],xy[ix,1]);
# Exact all-to-all nearest check
D=hav(mx[:,0,None],mx[:,1,None],xy[None,:,0],xy[None,:,1]); ix_exact=D.argmin(axis=1); print('nearest assignments equirect vs great circle mismatch',int((ix!=ix_exact).sum()),'distance max',exact.max(),'distance percentiles',np.percentile(exact,[0,25,50,75,90,100]))
# nearest score, IDW4 scores
Y_a=a.predicted_ug_m3.to_numpy(); Y_b=b.predicted_ug_m3.to_numpy(); obs=m.pm25_ug_m3.to_numpy()
def score(pa, sel=np.ones(len(obs),bool)):
 e=pa[sel]-obs[sel]; return {'n':int(sel.sum()),'bias':round(float(e.mean()),3),'MAE':round(float(np.abs(e).mean()),3),'RMSE':round(float(np.sqrt(np.mean(e**2))),3),'r':round(float(np.corrcoef(pa[sel],obs[sel])[0,1]),3)}
# IDW based on distance from monitor to product points; local equirect coords km. 4 nearest, weights 1/d^2
Dq=np.linalg.norm(qm[:,None,:]-q[None,:,:],axis=2)
kidx=np.argsort(Dq,axis=1)[:,:4]; kd=np.take_along_axis(Dq,kidx,axis=1)
w=1/np.maximum(kd,1e-6)**2; w=w/w.sum(axis=1,keepdims=True)
idwa=(Y_a[kidx]*w).sum(axis=1); idwb=(Y_b[kidx]*w).sum(axis=1)
print('nearest metrics A/B',score(Y_a[ix_exact]),score(Y_b[ix_exact]))
print('IDW4 metrics A/B',score(idwa),score(idwb))
print('IDW difference stats',pd.Series(idwb-idwa).describe(percentiles=[.25,.5,.75,.9]).to_dict(),'no diff',int(np.sum(np.abs(idwb-idwa)<1e-9)))
# table by nearest affected group; metrics and monitor error statuses
changed=Y_b-Y_a; region=changed[ix_exact]>0
for s in [np.ones(len(obs),bool), region, ~region]:
 print('subset',int(s.sum()),'nearest A,B',score(Y_a[ix_exact],s),score(Y_b[ix_exact],s),'IDW A,B',score(idwa,s),score(idwb,s))
print('within region nearest errors A>obs, B>obs, B abs error smaller',int(((Y_a[ix_exact]-obs)>0)[region].sum()),int(((Y_b[ix_exact]-obs)>0)[region].sum()),int((np.abs(Y_b[ix_exact]-obs)<np.abs(Y_a[ix_exact]-obs))[region].sum()))
# linear interpolation performance only where in hull
from scipy.interpolate import LinearNDInterpolator
la=LinearNDInterpolator(q,Y_a); lb=LinearNDInterpolator(q,Y_b); pa=la(qm); pb=lb(qm); inside=np.isfinite(pa)&np.isfinite(pb); print('linear in-hull n',inside.sum(),'A/B',score(pa,inside),score(pb,inside),'affected by interpolation',int(np.sum((pb-pa)[inside]>1e-8)),'diff percentiles',np.percentile((pb-pa)[inside],[0,25,50,75,100]))
