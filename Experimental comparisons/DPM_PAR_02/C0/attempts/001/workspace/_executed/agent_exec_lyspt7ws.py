import rasterio,os,json,numpy as np
w=os.environ['AGENT_WORKSPACE']; paths=[os.path.join(w,n) for n in ['miami_elevation.tif','miami_landcover.tif']]
with rasterio.open(paths[0]) as a, rasterio.open(paths[1]) as b:
 print('elev',a.width,a.height,a.crs,a.transform,a.nodata,a.dtypes,'bounds',a.bounds,'filesize',os.path.getsize(paths[0]))
 print('land',b.width,b.height,b.crs,b.transform,b.nodata,b.dtypes,'bounds',b.bounds,'filesize',os.path.getsize(paths[1]))
 print('grid_match',a.width==b.width and a.height==b.height and a.crs==b.crs and a.transform==b.transform)
 x=a.read(1); y=b.read(1)
 print('mask agreement',np.array_equal(x==-9999,y==0),'elev range',float(x[x!=-9999].min()),float(x[x!=-9999].max()),'land uniques',np.unique(y).tolist())
print('metadata valid',json.load(open(os.path.join(w,'grid_metadata.json')))['grid'])