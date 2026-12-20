import os, pyproj, sqlite3
print('proj ver',pyproj.proj_version_str,'data',pyproj.datadir.get_data_dir())
p=pyproj.datadir.get_data_dir()+'/proj.db';print('file',os.path.exists(p),sqlite3.connect(p).execute('select key,value from metadata where key="DATABASE.LAYOUT.VERSION.MINOR"').fetchone())
try:
 from pyproj import Transformer
 t=Transformer.from_crs('EPSG:4326','EPSG:2263',always_xy=True)
 print(t.transform(-73.9,40.7))
except Exception as e:print(repr(e))