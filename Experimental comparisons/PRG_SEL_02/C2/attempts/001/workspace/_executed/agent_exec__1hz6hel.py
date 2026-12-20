import rasterio, os, fiona, json
r='/tmp/gis_run_6gaj9k3t/input/landcover_az.tif'; v='/tmp/gis_run_6gaj9k3t/input/tracts_az.gpkg'
with rasterio.open(r) as ds:
 print('RASTER',ds.profile,'bounds',ds.bounds,'blocks',ds.block_shapes,'overviews',ds.overviews(1),'tags',ds.tags(),'bandtags',ds.tags(1))
 print('mask flags',ds.mask_flag_enums,'colorinterp',ds.colorinterp)
 print('unique small?')
import fiona
print('layers',fiona.listlayers(v))
for layer in fiona.listlayers(v):
 with fiona.open(v,layer=layer) as src:
  print('VECTOR',layer, len(src),src.crs,src.schema,src.bounds)
  for ft in list(src)[:2]: print(dict(ft['properties']))