import rasterio, os, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
r=rasterio.open(os.path.join(D,'landcover_pa.tif'))
print('raster',r.crs,r.transform,r.width,r.height,r.bounds,r.dtypes,r.nodata,r.count,r.descriptions,r.tags())
print('stats',r.read(1,masked=True).min(),r.read(1,masked=True).max())
for fn in ['tracts_pa.gpkg','counties.geojson']:
 p=os.path.join(D,fn)
 try:
  v=gpd.read_file(p); print(fn,v.shape,v.crs,v.columns.tolist()); print(v.head(2).to_string())
  print(v.dtypes)
 except Exception as e: print(type(e).__name__,e)