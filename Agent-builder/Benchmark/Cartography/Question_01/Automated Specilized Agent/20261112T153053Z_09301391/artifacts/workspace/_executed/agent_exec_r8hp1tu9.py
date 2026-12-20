import os,glob
for base in ['/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj','/bigdata/s0/abk6234/conda_envs/gis_skill_builder/lib/python3.11/site-packages/pyproj/proj_dir/share/proj','/opt/conda/share/proj']:
 print(base,os.path.exists(base),glob.glob(base+'/*proj.db')[:3])
