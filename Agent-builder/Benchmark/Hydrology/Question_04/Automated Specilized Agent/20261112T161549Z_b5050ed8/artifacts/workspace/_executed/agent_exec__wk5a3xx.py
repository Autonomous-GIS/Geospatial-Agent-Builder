import glob,os
for p in ['/usr/share/grass*/docs/html/r.watershed.html','/usr/share/grass*/docs/html/r.water.outlet.html','/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/grass*/docs/html/r.watershed.html']:
 print(p,glob.glob(p))