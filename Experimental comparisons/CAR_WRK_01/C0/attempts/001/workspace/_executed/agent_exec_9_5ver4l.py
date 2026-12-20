import rasterio,numpy as np,os
p=os.environ['AGENT_DATA_DIR']
with rasterio.open(p+'/landcover_pa.tif') as r:
 a=r.read(1); v,c=np.unique(a,return_counts=True);print('meta',r.crs,r.bounds,r.res,r.nodata,r.width,r.height);print('vals',list(zip(v.tolist(),c.tolist())));print('tags',r.tags());print('band',r.tags(1))