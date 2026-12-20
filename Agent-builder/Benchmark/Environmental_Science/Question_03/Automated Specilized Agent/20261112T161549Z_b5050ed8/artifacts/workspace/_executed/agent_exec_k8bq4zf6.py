import os, pyproj, pathlib
print('pyproj',pyproj.__version__,'datadir',pyproj.datadir.get_data_dir())
print('env PROJ_LIB',os.getenv('PROJ_LIB'),'PROJ_DATA',os.getenv('PROJ_DATA'))
for p in ['/usr/share/proj','/usr/local/share/proj','/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj']:
 print(p,pathlib.Path(p).exists(),list(pathlib.Path(p).glob('proj.db'))[:1])
