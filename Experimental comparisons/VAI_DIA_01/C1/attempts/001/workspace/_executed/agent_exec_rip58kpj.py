import rasterio, os, numpy as np
p=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_wa.tif')
with rasterio.open(p) as s:
 a=s.read(1,window=((5540,8684),(5330,9249)))
 u,c=np.unique(a,return_counts=True)
 print(list(zip(u.tolist(),c.tolist())))