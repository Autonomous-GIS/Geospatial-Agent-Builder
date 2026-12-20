import rasterio, json, os, geopandas as gpd
r='/tmp/gis_run_8ujr4vb3/input/landcover_pa.tif'; v='/tmp/gis_run_8ujr4vb3/input/counties.geojson'
with rasterio.open(r) as ds:
 print(ds.profile); print('bounds',ds.bounds,'crs',ds.crs,'nodata',ds.nodata,'dtype',ds.dtypes,'bands',ds.count)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('overview',ds.overviews(1))
g=gpd.read_file(v); print(g.columns, len(g),g.crs); print(g.head(2).to_string()); print(g[g.astype(str).apply(lambda c:c.str.contains('Centre',case=False,na=False)).any(axis=1)].to_string())