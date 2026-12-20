import os, geopandas as gpd, rasterio
from pathlib import Path
from shapely.geometry import mapping
base=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(base/'counties.geojson')
sel=g[(g.NAME.str.casefold()=='centre') & (g.STATEFP.astype(str).str.zfill(2)=='42')]
print('selection',len(sel),sel[['GEOID','NAME','STATEFP','COUNTYFP','CENSUSAREA']].to_dict('records'))
print('valid',sel.geometry.is_valid.tolist(),'empty',sel.geometry.is_empty.tolist(),'bounds',sel.total_bounds)
with rasterio.open(base/'landcover_pa.tif') as s:
 gg=sel.to_crs(s.crs)
 print('raster bounds',s.bounds,'center bounds',gg.total_bounds,'geometry area',gg.geometry.area.tolist())
 from rasterio.mask import mask
 arr,trans=mask(s,[mapping(gg.geometry.iloc[0])],indexes=1,crop=True,all_touched=False,filled=False)
 import numpy as np
 valid=~np.ma.getmaskarray(arr)
 print('crop shape',arr.shape,'includecells',valid.sum(),'values/counts',np.unique(np.asarray(arr.data)[valid],return_counts=True),'trans',trans)
