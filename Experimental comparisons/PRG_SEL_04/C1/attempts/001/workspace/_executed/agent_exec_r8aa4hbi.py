import rasterio, geopandas as gpd, os, numpy as np
r=os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_pa.tif'); v=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')
with rasterio.open(r) as s:
 print('raster',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.transform,s.bounds,s.res,s.mask_flag_enums)
 a=s.read(1,masked=True); print('values',np.unique(a.compressed(),return_counts=True))
g=gpd.read_file(v); print(g.crs,g.columns, len(g)); print(g[['NAME','COUNTYFP']].head() if 'NAME' in g and 'COUNTYFP' in g else g.head()); print(g.geometry.geom_type.value_counts(),g.geometry.is_valid.all())