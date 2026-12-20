import os, rasterio, geopandas as gpd, numpy as np
root=os.environ['AGENT_DATA_DIR']
rpath=os.path.join(root,'landcover_pa.tif')
with rasterio.open(rpath) as s:
 print('RASTER',s.crs,s.transform,s.width,s.height,s.count,s.dtypes,s.nodata,s.bounds)
 print('tags',s.tags()); print('bandtags',s.tags(1)); print('colorinterp',s.colorinterp)
 a=s.read(1,masked=True); print('valid cells',a.count(),'unique',len(np.unique(a.compressed())),'codes/counts',dict(zip(*np.unique(a.compressed(),return_counts=True))))
g=gpd.read_file(os.path.join(root,'counties.geojson')); print('VECTOR',g.crs,g.columns, len(g)); print(g.head(2).to_string()); print(g.geometry.geom_type.value_counts())