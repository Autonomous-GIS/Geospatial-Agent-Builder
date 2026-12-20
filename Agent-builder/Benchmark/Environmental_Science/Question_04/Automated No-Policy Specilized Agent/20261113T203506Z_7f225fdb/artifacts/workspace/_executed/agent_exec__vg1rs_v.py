import os, rasterio, numpy as np, geopandas as gpd, pandas as pd
from scipy import ndimage
D=os.environ['AGENT_DATA_DIR']; files=['epa_2024_idw_8_neighbors.tif','epa_2024_screening_candidate_b.tif']
with rasterio.open(os.path.join(D,files[0])) as r: a=r.read(1); valid=(a!=r.nodata); transform=r.transform; crs=r.crs
with rasterio.open(os.path.join(D,files[1])) as r: b=r.read(1); valid2=(b!=r.nodata)
d=b-a; changed=valid&valid2&(np.abs(d)>0.05)
print('changed cells',changed.sum(),'fraction',changed.sum()/valid.sum(),'changes',np.unique(np.round(d[changed],3),return_counts=True))
lab,n=ndimage.label(changed,structure=np.ones((3,3)))
comps=[]
for i in range(1,n+1):
 rr,cc=np.where(lab==i); comps.append((len(rr),i,rr.min(),rr.max(),cc.min(),cc.max(),float(np.mean(d[rr,cc]))))
print('components sorted',sorted(comps,reverse=True)[:15])
# summarize per affected cells by raster coordinates, geographic approx transform bounds
y,x=np.where(changed)
print('affected bounds projected',transform*(x.min(),y.max()),transform*(x.max()+1,y.min()))
# affected vs unchanged raster levels
for label,m in [('affected',changed),('unchanged',valid&~changed)]:
 print(label, 'n',m.sum(),'idw mean',a[m].mean(),'candidate mean',b[m].mean(),'diff',d[m].mean(),'idw quant',np.quantile(a[m],[0,.25,.5,.75,1]))
# monitor in differing vs non pixels at coordinate
pts=gpd.read_file(os.path.join(D,'epa_2024_training_sites.gpkg')).to_crs(crs)
with rasterio.open(os.path.join(D,files[0])) as r:
 rows,cols=r.index([p.x for p in pts.geometry],[p.y for p in pts.geometry])
 obs=pts.pm25_ug_m3.to_numpy();
 for name,arr in [('idw8',a),('candidate',b)]:
  pred=arr[rows,cols].astype(float); pred[pred==-9999]=np.nan
  good=np.isfinite(pred)
  print(name,'valid',good.sum(),'RMSE',np.sqrt(np.mean((pred[good]-obs[good])**2)),'MAE',np.mean(abs(pred[good]-obs[good])),'bias',np.mean(pred[good]-obs[good]))
 pred_a=a[rows,cols]; pred_b=b[rows,cols]; dif=pred_b-pred_a
 for mname,m in [('on changed cell',dif>.05),('not changed',dif<=.05)]:
  good=m&(pred_a!=-9999)
  print(mname,'n',good.sum(),'obs mean',obs[good].mean() if good.any() else None,'idw err mean',np.mean(pred_a[good]-obs[good]) if good.any() else None,'B err mean',np.mean(pred_b[good]-obs[good]) if good.any() else None)
