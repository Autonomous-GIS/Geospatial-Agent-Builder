import os,pyproj
print('PROJ_LIB',os.environ.get('PROJ_LIB'))
print('PROJ_DATA',os.environ.get('PROJ_DATA'))
print('pyproj data',pyproj.datadir.get_data_dir())
print('proj db exists',os.path.exists(os.path.join(pyproj.datadir.get_data_dir(),'proj.db')))
