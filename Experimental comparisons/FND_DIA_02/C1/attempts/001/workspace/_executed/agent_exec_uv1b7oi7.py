import os, rasterio, json, collections, numpy as np
base=os.environ['AGENT_DATA_DIR']
for fn in ['elevation_tx.tif','landcover_tx.tif']:
 p=os.path.join(base,fn)
 with rasterio.open(p) as ds:
  print('\n',fn,'crs',ds.crs,'shape',ds.shape,'transform',ds.transform,'bounds',ds.bounds,'dtype',ds.dtypes,'nodata',ds.nodata,'count',ds.count,'maskflags',ds.mask_flag_enums)
  print('tags',ds.tags())
  a=ds.read(1,masked=True)
  print('valid',a.count(),'min/max',a.min(),a.max())
  if fn.startswith('land'):
   vals,cnt=np.unique(a.compressed(),return_counts=True)
   print('values/counts',list(zip(vals.tolist(),cnt.tolist()))[:100])
  else:
   print('sample stats',np.percentile(a.compressed()[::max(1,a.count()//100000)],[0,1,25,50,75,99,100]))
with open(os.path.join(base,'counties.geojson')) as f: g=json.load(f)
print('geojson keys',g.keys(),'features',len(g['features']))
for ft in g['features']:
 print(ft['properties']);
 if 'Travis' in str(ft['properties']): break