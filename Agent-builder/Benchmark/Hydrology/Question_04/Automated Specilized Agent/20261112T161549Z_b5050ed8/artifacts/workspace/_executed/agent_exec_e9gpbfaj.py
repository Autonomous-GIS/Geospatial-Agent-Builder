import os, json, glob
import geopandas as gpd
import rasterio
base=os.environ['AGENT_DATA_DIR']
for f in glob.glob(base+'/*.gpkg'):
 print('\n',os.path.basename(f))
 import fiona
 print('layers',fiona.listlayers(f))
 for lyr in fiona.listlayers(f):
  x=gpd.read_file(f,layer=lyr)
  print(lyr, len(x), x.crs, x.geom_type.value_counts().to_dict(), x.total_bounds.tolist())
  print(x.drop(columns='geometry').to_string(index=False)[:2500])
  print('geom validity',x.geometry.is_valid.value_counts().to_dict(),'areas',x.geometry.area.tolist()[:10])
f=glob.glob(base+'/*.tif')[0]
with rasterio.open(f) as ds:
 print('\nDEM',ds.profile,'bounds',ds.bounds,'nodata',ds.nodata,'tags',ds.tags())
