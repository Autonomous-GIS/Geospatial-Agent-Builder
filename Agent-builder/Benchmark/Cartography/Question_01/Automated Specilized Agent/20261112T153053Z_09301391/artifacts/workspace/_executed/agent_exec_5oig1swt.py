import os, glob, pyproj
print('proj',pyproj.__version__,pyproj.datadir.get_data_dir(), os.environ.get('PROJ_LIB'), os.environ.get('PROJ_DATA'))
print(glob.glob('/usr/share/proj/proj.db')+glob.glob('/usr/local/share/proj/proj.db'))
