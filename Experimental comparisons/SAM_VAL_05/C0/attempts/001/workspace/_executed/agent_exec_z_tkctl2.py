import geopandas as gpd, rasterio, os, numpy as np
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from libpysal.weights import Queen,Rook,KNN
from scipy.spatial.distance import pdist
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg'); g=gpd.read_file(p); g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy().sort_values('GEOID').reset_index(drop=True)
with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')) as r:
 g=g.to_crs(r.crs); win=from_bounds(*g.total_bounds,transform=r.transform).round_offsets().round_lengths(); arr=r.read(1,window=win); tr=r.window_transform(win)
 labels=rasterize(((geom,i+1) for i,geom in enumerate(g.geometry)),out_shape=arr.shape,transform=tr,fill=0,dtype='int16',all_touched=False)
 valid=(labels>0)&(arr!=0)
 den=np.bincount(labels[valid],minlength=len(g)+1)[1:]
 dev=np.bincount(labels[valid & np.isin(arr,[21,22,23,24])],minlength=len(g)+1)[1:]
 print('pixels tract min/max',den.min(),den.max(),'zero',sum(den==0),'valid',int(den.sum()),'dev',int(dev.sum()),'shares range', (dev/den).min(),(dev/den).max())
 g['share']=dev/den
 for W in [Queen.from_dataframe(g),Rook.from_dataframe(g),KNN.from_dataframe(g,k=4),KNN.from_dataframe(g,k=8)]:
  print(W.__class__.__name__,len(W.islands),len(W.neighbors),W.n_components, sorted(set(map(len,W.neighbors.values()))), 'edges',W.s0)
 print('share stats',g.share.describe().to_dict())
 print('tract ordering',g.GEOID.iloc[[0,-1]].tolist())