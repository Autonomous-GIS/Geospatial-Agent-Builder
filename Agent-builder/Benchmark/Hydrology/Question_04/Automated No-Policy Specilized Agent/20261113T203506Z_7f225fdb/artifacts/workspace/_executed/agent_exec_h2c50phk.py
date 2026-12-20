import rasterio,os,numpy as np
from pyproj import Transformer
r=rasterio.open(os.path.join(os.environ['AGENT_WORKSPACE'],'dem_accum.tif'));x,y=Transformer.from_crs(4326,26918,always_xy=True).transform(-76.277181,40.050097); row,col=r.index(x,y)
a=r.read(1,window=((row-300,row+301),(col-300,col+301)))
for rad in [50,100,250,500,1000,2000,3000]:
 n=rad//10; w=a[300-n:301+n,300-n:301+n]; ix=np.unravel_index(np.argmax(np.abs(w)),w.shape); print(rad,'maxabs',w[ix], 'maxpositive',w.max(),'min',w.min(),'within',np.sum(w>0))
