import shutil
for x in ['gdalinfo','gdal_fillnodata.py','gdalwarp','grass','whitebox_tools','saga_cmd','mpiexec','gdaldem']:
 print(x,shutil.which(x))
from osgeo import gdal
print('gdal',gdal.VersionInfo())