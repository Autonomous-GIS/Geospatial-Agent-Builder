import os, pyproj
print('pyproj',pyproj.__version__)
print('proj version',pyproj.proj_version_str)
print('data_dir',pyproj.datadir.get_data_dir())
print('proj_lib_env',os.environ.get('PROJ_LIB'))
print('data path exists',os.path.exists(pyproj.datadir.get_data_dir()),'proj.db',os.path.exists(os.path.join(pyproj.datadir.get_data_dir(),'proj.db')))
