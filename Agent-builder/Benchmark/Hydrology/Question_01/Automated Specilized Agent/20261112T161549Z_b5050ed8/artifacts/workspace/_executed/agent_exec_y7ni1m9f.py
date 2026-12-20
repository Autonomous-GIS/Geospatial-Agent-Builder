import shutil
for exe in ['gdalinfo','gdalwarp','gdal_translate','gdal_rasterize','gdal_fillnodata.py','grass','whitebox_tools','saga_cmd']:
 print(exe,shutil.which(exe))
