import os, pyproj, sys
print('pyproj',pyproj.__version__, 'datadir',pyproj.datadir.get_data_dir())
for p in ['/usr/share/proj','/usr/local/share/proj','/opt/conda/share/proj','/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj']:
 print(p,os.path.exists(p),os.listdir(p)[:4] if os.path.isdir(p) else '')
import os
print('PROJ env', {k:v for k,v in os.environ.items() if 'PROJ' in k})