import sqlite3, os
p='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj/proj.db'
print(os.path.getsize(p), sqlite3.connect(p).execute('pragma user_version').fetchone())
print(sqlite3.connect(p).execute('select * from metadata where name like "%LAYOUT%"').fetchall())