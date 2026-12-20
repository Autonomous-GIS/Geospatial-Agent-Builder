import rasterio, geopandas as gpd, os, numpy as np
D=os.environ['AGENT_DATA_DIR']
for f in ['elevation_tx.tif','landcover_tx.tif']:
 p=os.path.join(D,f)
 with rasterio.open(p) as ds:
  print('\n',f,ds.profile)
  print('bounds',ds.bounds,'crs',ds.crs,'transform',ds.transform,'nodatavals',ds.nodatavals)
  print('tags',ds.tags())
  print('band tags',ds.tags(1))
  print('overview',ds.overviews(1))
  a=ds.read(1,masked=True)
  print('shape',a.shape,'dtype',a.dtype,'valid',a.count(),'minmax',a.min(),a.max())
  if 'landcover' in f: print('unique',np.unique(a.compressed(),return_counts=True))
  else: print('quantiles',np.quantile(a.compressed(),[0,.25,.5,.75,1]))
g=gpd.read_file(os.path.join(D,'counties.geojson'))
print('\nvector',g.crs,g.shape,g.columns,g.geom_type.value_counts())
print(g.head())
print(g[g.astype(str).apply(lambda c:c.str.contains('Travis',case=False)).any(axis=1)].to_string())