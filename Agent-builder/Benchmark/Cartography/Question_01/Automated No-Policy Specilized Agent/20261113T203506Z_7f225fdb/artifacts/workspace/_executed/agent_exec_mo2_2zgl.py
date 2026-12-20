import pyproj, os
print(pyproj.__version__,pyproj.datadir.get_data_dir())
print(os.path.exists(pyproj.datadir.get_data_dir()+'/proj.db'))
print(os.environ.get('PROJ_LIB'))