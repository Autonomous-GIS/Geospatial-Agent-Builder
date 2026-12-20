import os, pyproj
print(pyproj.__version__,pyproj.datadir.get_data_dir(),os.path.exists(pyproj.datadir.get_data_dir()))
