import rasterio, pandas as pd, numpy as np, os
p=os.environ['AGENT_WORKSPACE']
with rasterio.open(p+'/harris_hospital_intensity.tif') as ds:
 print(ds.count,ds.crs,ds.transform,ds.nodata,ds.descriptions,ds.shape)
 a=ds.read(masked=True)
 for z in a:
  v=z.compressed(); q=np.quantile(v,.9); print('n',len(v),'finite',np.isfinite(v).all(),'min/max/q90',v.min(),v.max(),q,'geq',np.sum(v>=q),'equal',np.sum(v==q),'area',np.sum(v>=q)*.25)
print(pd.read_csv(p+'/scale_sensitivity.csv').to_string(index=False))