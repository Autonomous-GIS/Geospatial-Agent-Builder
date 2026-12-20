import os, geopandas as gpd, rasterio
D=os.environ['AGENT_DATA_DIR']
for f in os.listdir(D):
 p=os.path.join(D,f)
 if f.endswith('.gpkg'):
  import fiona
  print('\n',f, fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   x=gpd.read_file(p,layer=lyr)
   print(lyr, 'features',len(x),'crs',x.crs,'geom',x.geom_type.value_counts().to_dict(),'bounds',x.total_bounds,'cols',list(x.columns))
   print(x.drop(columns='geometry').head(3).to_string(index=False))
 elif f.endswith('.tif'):
  with rasterio.open(p) as r: print('\n',f,r.crs,r.bounds,r.res,r.width,r.height,r.nodata,r.dtypes,r.tags())