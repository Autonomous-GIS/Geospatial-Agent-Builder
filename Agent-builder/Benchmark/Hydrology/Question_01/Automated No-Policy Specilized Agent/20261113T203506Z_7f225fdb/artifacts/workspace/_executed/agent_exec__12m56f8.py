import geopandas as gpd, os, rasterio
D=os.environ['AGENT_DATA_DIR']
for fn in ['H02_regional.gpkg','conestoga_outlet.gpkg']:
 p=os.path.join(D,fn)
 print('\n',fn,gpd.list_layers(p))
 for layer in gpd.list_layers(p).name:
  g=gpd.read_file(p,layer=layer)
  print(layer,len(g),g.crs, g.geom_type.value_counts().to_dict(),g.columns.tolist())
  print(g.head(3).drop(columns='geometry').to_string(index=False))
  print('bounds',g.total_bounds)
r=rasterio.open(os.path.join(D,'H01_lancaster_dem.tif'))
print('\nDEM',r.crs,r.bounds,r.res,r.shape,r.nodata,r.dtypes)
