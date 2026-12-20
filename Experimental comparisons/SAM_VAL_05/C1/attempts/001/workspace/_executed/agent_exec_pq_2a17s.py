import geopandas as gpd, rasterio, os, numpy as np
from pathlib import Path
from rasterio.mask import mask
root=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(root/'tracts_az.gpkg')
g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy()
with rasterio.open(root/'landcover_az.tif') as r:
 print('geom crs',g.crs,'n',len(g),'valid',g.geometry.is_valid.all(),'empty',g.geometry.is_empty.sum())
 if g.crs!=r.crs: g=g.to_crs(r.crs)
 vals=[]
 for geom in g.geometry:
  arr,_=mask(r,[geom],crop=True,filled=True,nodata=0,all_touched=False)
  a=arr[0]; land=(a!=0)&(a!=11); dev=np.isin(a,[21,22,23,24]); vals.append((np.count_nonzero(land),np.count_nonzero(dev)))
 z=np.array(vals)
 shares=z[:,1]/z[:,0]
 print('pixels denominator minmax',z[:,0].min(),z[:,0].max(),'missing',np.sum(z[:,0]==0))
 print('shares summary',np.min(shares),np.quantile(shares,[.25,.5,.75]),np.mean(shares),np.max(shares))
 from libpysal.weights import Queen,KNN
 q=Queen.from_dataframe(g,ids=g.GEOID.tolist(), silence_warnings=True)
 print('queen components/islands',q.n_components,len(q.islands),'edges',q.nonzero,'min/max neigh',min(map(len,q.neighbors.values())),max(map(len,q.neighbors.values())))
 k=KNN.from_dataframe(g,ids=g.GEOID.tolist(),k=4)
 print('knn comps',k.n_components,'edges',k.nonzero,'islands',len(k.islands))