import pyproj, pathlib
p=pathlib.Path(pyproj.datadir.get_data_dir())
print([x.name for x in p.iterdir()][:20])
print('proj db', (p/'proj.db').exists())
