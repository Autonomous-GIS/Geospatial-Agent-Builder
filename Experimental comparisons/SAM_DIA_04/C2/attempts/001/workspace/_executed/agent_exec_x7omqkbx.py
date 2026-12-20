import rasterio, geopandas as gpd, os, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
r=rasterio.open(p/'landcover_az.tif')
print('raster',r.count,r.width,r.height,r.crs,r.transform,r.bounds,r.res,r.dtypes,r.nodata,r.units,r.descriptions)
print('tags',r.tags())
print('bandtags',r.tags(1))
print('mask flags',r.mask_flag_enums)
print('layers',gpd.list_layers(p/'tracts_az.gpkg'))
for lyr in gpd.list_layers(p/'tracts_az.gpkg').name:
 g=gpd.read_file(p/'tracts_az.gpkg',layer=lyr,rows=5)
 print('layer',lyr,'crs',g.crs,'cols',g.columns.tolist(),'dtypes',g.dtypes.astype(str).to_dict())
 print(g.drop(columns='geometry').head())
