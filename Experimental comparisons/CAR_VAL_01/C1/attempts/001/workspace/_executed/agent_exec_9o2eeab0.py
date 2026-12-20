import os, rasterio, geopandas as gpd, numpy as np
from rasterio.mask import mask
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'counties.geojson'))
king=g[g.GEOID.astype(str)=='53033'];print('King rows',len(king),king[['GEOID','NAME','CENSUSAREA']].to_string(index=False), 'valid',king.geometry.is_valid.tolist())
with rasterio.open(os.path.join(D,'landcover_wa.tif')) as ds:
 print('tags dataset namespaces',ds.tag_namespaces())
 # raster unique via block windows in bounds King
 kg=king.to_crs(ds.crs)
 print('king bounds',kg.total_bounds)
 out, tr=mask(ds,kg.geometry, crop=True, all_touched=False)
 vals,cnt=np.unique(out[0],return_counts=True)
 print('masked shape',out.shape,'values/counts',list(zip(vals.tolist(),cnt.tolist())),'sum',cnt.sum())
 # source overall unique
 u,c=np.unique(ds.read(1),return_counts=True);print('all unique',list(zip(u.tolist(),c.tolist())))