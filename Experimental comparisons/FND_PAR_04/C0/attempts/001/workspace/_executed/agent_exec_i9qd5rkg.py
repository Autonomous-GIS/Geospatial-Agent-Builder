import geopandas as gpd, rasterio, os
base=os.environ['AGENT_DATA_DIR']
for f in ['roads_az.gpkg','counties.geojson']:
 p=os.path.join(base,f)
 if f.endswith('gpkg'):
  import fiona; print(f, fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   d=gpd.read_file(p,layer=lyr,rows=3); print(lyr,d.crs,d.columns.tolist(),d.head(2).to_string())
 else:
  d=gpd.read_file(p); print(f,d.crs,d.columns.tolist(),d.head(3).to_string())
r=rasterio.open(os.path.join(base,'landcover_az.tif')); print(r.profile, r.bounds, r.crs, r.nodata)
