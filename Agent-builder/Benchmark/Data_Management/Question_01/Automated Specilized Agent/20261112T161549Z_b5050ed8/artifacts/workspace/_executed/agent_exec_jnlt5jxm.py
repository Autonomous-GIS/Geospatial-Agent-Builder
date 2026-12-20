import os, pyproj, importlib.util
from pathlib import Path
print('pyproj data',pyproj.datadir.get_data_dir(),Path(pyproj.datadir.get_data_dir()).exists())
print('env proj',os.environ.get('PROJ_LIB'),os.environ.get('PROJ_DATA'))
print('pyproj version',pyproj.__version__)
print('pyogrio gdal',__import__('pyogrio').__gdal_version__)
