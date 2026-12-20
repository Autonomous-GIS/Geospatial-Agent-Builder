import os,numpy as np,rasterio
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for n in [4,8]:
 with rasterio.open(D/f'epa_2024_idw_{n}_neighbors.tif') as ds: a=ds.read(1); m=a!=-9999
 for ax,label in [(0,'vertical'),(1,'horizontal')]:
  sl=[slice(None),slice(None)]; sl2=[slice(None),slice(None)]; sl[ax]=slice(0,-1);sl2[ax]=slice(1,None)
  q1=a[tuple(sl)];q2=a[tuple(sl2)]; ok=m[tuple(sl)]&m[tuple(sl2)]
  print(n,label,'adjacent absolute difference mean',float(np.mean(abs(q2[ok]-q1[ok]))),'p95',float(np.quantile(abs(q2[ok]-q1[ok]),.95)), 'pairs',int(ok.sum()))