import sqlite3
p='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj/proj.db'; c=sqlite3.connect(p)
print(c.execute('select key,value from metadata').fetchmany(20))