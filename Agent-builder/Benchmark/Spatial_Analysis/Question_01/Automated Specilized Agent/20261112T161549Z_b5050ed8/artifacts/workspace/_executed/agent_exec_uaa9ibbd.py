import pyproj,os
print('pyproj',pyproj.__version__,'data',pyproj.datadir.get_data_dir())
print('proj env',os.environ.get('PROJ_LIB'))
print('exists',os.path.exists(pyproj.datadir.get_data_dir()),'epsg2263',pyproj.CRS.from_epsg(2263))
