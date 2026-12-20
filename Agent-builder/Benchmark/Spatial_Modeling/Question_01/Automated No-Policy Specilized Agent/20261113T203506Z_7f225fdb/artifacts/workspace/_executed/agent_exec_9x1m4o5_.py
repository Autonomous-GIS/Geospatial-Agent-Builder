import geopandas as gpd, os, numpy as np, pandas as pd
from pathlib import Path
from pyproj import Transformer
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_squared_error, mean_absolute_error
from sklearn.linear_model import LinearRegression
D=Path(os.environ['AGENT_DATA_DIR']); m=gpd.read_file(D/'pm25_2024_eligible_monitors.gpkg'); t=gpd.read_file(D/'pm25_unsampled_locations.gpkg')
tr=Transformer.from_crs(4326,5070,always_xy=True)
X=np.array(tr.transform(m.geometry.x.values,m.geometry.y.values)).T/1000
Y=m.pm25_ug_m3.values
# trend dependence
Z=(X-X.mean(axis=0))/100
lr=LinearRegression().fit(Z,Y); print('trend coeff per 100km',lr.coef_,'R2',lr.score(Z,Y),'intercept',lr.intercept_)
# spatial clustering groups
labels=KMeans(n_clusters=5,random_state=42,n_init=20).fit_predict(X)
cv=GroupKFold(n_splits=5); results=[]
for method in ['mean','linear']+[f'idw{p}' for p in [1,1.5,2,3,4]]+['linear_idw1','linear_idw2','linear_idw3']:
 predall=np.zeros(len(Y)); foldmetrics=[]
 for train,test in cv.split(X,Y,labels):
  if method=='mean': pred=np.repeat(Y[train].mean(),len(test))
  elif method=='linear':
   mod=LinearRegression().fit((X[train]-X.mean(0))/100,Y[train]); pred=mod.predict((X[test]-X.mean(0))/100)
  else:
   Dm=cdist(X[test],X[train]);
   if method.startswith('linear_idw'):
    p=float(method.replace('linear_idw','')); mod=LinearRegression().fit((X[train]-X.mean(0))/100,Y[train]); base=mod.predict((X[test]-X.mean(0))/100); res=Y[train]-mod.predict((X[train]-X.mean(0))/100)
   else: p=float(method[3:]); base=np.zeros(len(test)); res=Y[train]
   # exact site near threshold use near monitor; else IDW weighted, no cap distance
   w=1/np.maximum(Dm,1e-8)**p; pred=base+(w@res)/w.sum(axis=1)
  predall[test]=pred
  foldmetrics.append((np.sqrt(mean_squared_error(Y[test],pred)),mean_absolute_error(Y[test],pred),float(np.mean(pred-Y[test]))))
 results.append({'method':method,'rmse':np.sqrt(mean_squared_error(Y,predall)),'mae':mean_absolute_error(Y,predall),'bias':np.mean(predall-Y),'fold_rmse': [round(a[0],3) for a in foldmetrics]})
print(pd.DataFrame(results).to_string(index=False))
print('cluster sizes',np.bincount(labels))