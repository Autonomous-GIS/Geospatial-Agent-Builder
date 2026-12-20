import rasterio
with rasterio.open('/tmp/gis_run_6oqpqpc5/input/landcover_wa.tif') as d: print(d.crs.is_projected,d.crs.linear_units,d.crs.linear_units_factor)