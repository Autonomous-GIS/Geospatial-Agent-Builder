import rasterio
with rasterio.open(__import__('os').environ['AGENT_DATA_DIR']+'/landcover_az.tif') as d:
 print(d.crs.is_projected, d.crs.linear_units, d.crs.linear_units_factor)
