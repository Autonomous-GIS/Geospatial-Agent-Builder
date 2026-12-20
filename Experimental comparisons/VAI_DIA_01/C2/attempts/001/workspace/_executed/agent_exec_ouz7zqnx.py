import rasterio, geopandas as gpd, pathlib, os, json
r=pathlib.Path(os.environ['AGENT_DATA_DIR'])
with rasterio.open(r/'landcover_wa.tif') as ds:
 print('raster',ds.driver, ds.count,ds.width,ds.height,ds.dtypes,ds.crs,ds.transform,ds.bounds,ds.res,ds.nodata,ds.mask_flag_enums)
 print('tags',ds.tags()); print('band tags',ds.tags(1)); print('overviews',ds.overviews(1))
g=gpd.read_file(r/'counties.geojson'); print('vector',g.crs,len(g),g.columns.tolist()); print(g.head(2).to_string()); print(g.geometry.geom_type.value_counts().to_dict()); print(g[g.astype(str).apply(lambda c:c.str.contains('King',case=False).any(),axis=1)].drop(columns='geometry').to_string())
try: import rasterstats; print('rasterstats',rasterstats.__version__)
except Exception as e: print('no rasterstats',e)
