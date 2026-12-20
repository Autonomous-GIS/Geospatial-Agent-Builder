import os, geopandas as gpd, rasterio
base=os.environ['AGENT_DATA_DIR']
for f in ['roads_pa.gpkg','counties.geojson']:
 p=os.path.join(base,f)
 print('\n',f)
 if f.endswith('gpkg'):
  import fiona
  print(fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   x=gpd.read_file(p,layer=layer,rows=3);print(layer, x.crs,x.columns, x.head(2).to_dict('records'))
 else:
  x=gpd.read_file(p);print(x.crs,x.columns,len(x));print(x.head(2).to_dict('records'))
p=os.path.join(base,'landcover_pa.tif')
with rasterio.open(p) as ds:
 print('raster',ds.crs,ds.bounds,ds.res,ds.width,ds.height,ds.count,ds.dtypes,ds.nodata,ds.tags(),ds.colormap(1) if ds.count==1 else None)
