import os, warnings, numpy as np, geopandas as gpd, pandas as pd
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel, DotProduct
from sklearn.metrics import mean_absolute_error, mean_squared_error
D=os.environ['AGENT_DATA_DIR']; m=gpd.read_file(os.path.join(D,'pm25_2024_eligible_monitors.gpkg')); t=gpd.read_file(os.path.join(D,'pm25_unsampled_locations.gpkg'))
lat0=np.mean(np.r_[[p.y for p in m.geometry],[p.y for p in t.geometry]])
def xy(gdf):
 lat=np.array([p.y for p in gdf.geometry]); lon=np.array([p.x for p in gdf.geometry]); return np.c_[lon*111.32*np.cos(np.deg2rad(lat0)),lat*111.32]
Xm=xy(m); Xt=xy(t); y=m.pm25_ug_m3.to_numpy(); X=(Xm-Xm.mean(axis=0))/100.; XT=(Xt-Xm.mean(axis=0))/100.
fold=KMeans(n_clusters=5,n_init=20,random_state=12).fit_predict(X)
# Each held-out fold is a geographically clustered region. Compare methods on all held-out predictions.
pred={name:np.full(len(y),np.nan) for name in ['regional_mean','linear_plane','IDW_p2','GP_Matern','plane_plus_GP_resid','GP_linear_plus_Matern']}
foldlogs=[]
with warnings.catch_warnings():
 warnings.simplefilter('ignore')
 for k in range(5):
  tr=fold!=k; te=~tr
  pred['regional_mean'][te]=y[tr].mean()
  lr=LinearRegression().fit(X[tr],y[tr]); pred['linear_plane'][te]=lr.predict(X[te])
  d=cdist(X[te],X[tr]); w=1/np.maximum(d,1e-5)**2; pred['IDW_p2'][te]=(w@y[tr])/w.sum(axis=1)
  # GP with constant mean via normalized y; Matérn covariance plus nugget
  kern=ConstantKernel(1.0,(0.05,20.0))*Matern(length_scale=1.0,length_scale_bounds=(0.1,10),nu=1.5)+WhiteKernel(noise_level=0.15,noise_level_bounds=(0.005,2.0))
  gp=GaussianProcessRegressor(kernel=kern,normalize_y=True,n_restarts_optimizer=2,random_state=5).fit(X[tr],y[tr])
  pred['GP_Matern'][te]=gp.predict(X[te])
  # deterministic planar drift plus Matérn residual GP
  lr2=LinearRegression().fit(X[tr],y[tr]); resid=y[tr]-lr2.predict(X[tr])
  kern2=ConstantKernel(1.0,(0.05,20))*Matern(length_scale=1.0,length_scale_bounds=(0.1,10),nu=1.5)+WhiteKernel(noise_level=0.15,noise_level_bounds=(0.005,2.0))
  gp2=GaussianProcessRegressor(kernel=kern2,normalize_y=False,n_restarts_optimizer=2,random_state=5).fit(X[tr],resid)
  pred['plane_plus_GP_resid'][te]=lr2.predict(X[te])+gp2.predict(X[te])
  # full GP covariance with linear component and Matern component
  kern3=DotProduct(sigma_0=0.1,sigma_0_bounds=(1e-3,2.0))+ConstantKernel(1.0,(.05,20))*Matern(length_scale=1.0,length_scale_bounds=(.1,10),nu=1.5)+WhiteKernel(noise_level=.15,noise_level_bounds=(.005,2.0))
  gp3=GaussianProcessRegressor(kernel=kern3,normalize_y=True,n_restarts_optimizer=2,random_state=5).fit(X[tr],y[tr])
  pred['GP_linear_plus_Matern'][te]=gp3.predict(X[te])
  foldlogs.append({'fold':int(k),'n_test':int(te.sum()),'training_mean':float(y[tr].mean()),'kernel_gp':str(gp.kernel_),'kernel_drift_resid':str(gp2.kernel_),'kernel_full':str(gp3.kernel_)})
for name,v in pred.items(): print(name,'MAE',round(mean_absolute_error(y,v),3),'RMSE',round(mean_squared_error(y,v)**.5,3),'Bias',round(float(np.mean(v-y)),3))
print('fold sizes',np.bincount(fold).tolist())
print('kernels')
for row in foldlogs: print(row)
