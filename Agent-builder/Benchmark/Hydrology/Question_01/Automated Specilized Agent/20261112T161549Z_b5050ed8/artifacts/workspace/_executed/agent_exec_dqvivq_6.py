import os, pyproj
for p in [pyproj.datadir.get_data_dir(),'/usr/share/proj','/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj']:
 print(p, os.path.exists(p), os.path.exists(os.path.join(p,'proj.db')))
