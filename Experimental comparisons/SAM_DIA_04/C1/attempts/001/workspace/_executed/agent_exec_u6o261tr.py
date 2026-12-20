import geopandas as gpd, rasterio, os
base=os.environ['AGENT_DATA_DIR']
vec=os.path.join(base,'tracts_az.gpkg'); tif=os.path.join(base,'landcover_az.tif')
g=gpd.read_file(vec)
print('GPKG',len(g),g.crs,g.columns.tolist(),g.geom_type.value_counts().to_dict())
print(g.head(3).to_string())
with rasterio.open(tif) as r:
 print('RASTER',r.crs,r.transform,r.width,r.height,r.bounds,r.count,r.dtypes,r.nodata)
 print('tags',r.tags(), 'bandtags',r.tags(1))
 print('mask flags',r.mask_flag_enums)
 print('block',r.block_shapes)
