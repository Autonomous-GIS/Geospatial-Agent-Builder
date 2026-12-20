import rasterio, geopandas as gpd, pathlib, os, numpy as np
from rasterio.mask import mask
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(r/'counties.geojson')
print('cols',g.columns.tolist(),'features',len(g),'crs',g.crs)
k=g[(g.NAME=='King') & (g.STATEFP.astype(str).str.zfill(2)=='53')]
print('King',len(k),k[['GEOID','NAME','STATEFP','COUNTYFP']].to_dict('records'))
with rasterio.open(r/'landcover_wa.tif') as ds:
 a=ds.read(1,masked=True)
 vals,counts=np.unique(a.compressed(),return_counts=True)
 print('all unique',list(zip(vals.tolist(),counts.tolist())))
 print('valid mask count',int((~a.mask).sum()),'total',a.size)
 try:
  arr, tr=mask(ds,[k.to_crs(ds.crs).geometry.iloc[0]],crop=True,filled=False,all_touched=False)
  d=arr[0]; v,c=np.unique(d.compressed(),return_counts=True); print('King crop shape',d.shape,'transform',tr,'values',list(zip(v.tolist(),c.tolist())),'total inside centers',d.count(),'total window',d.size)
 except Exception as e: print(type(e),e)
