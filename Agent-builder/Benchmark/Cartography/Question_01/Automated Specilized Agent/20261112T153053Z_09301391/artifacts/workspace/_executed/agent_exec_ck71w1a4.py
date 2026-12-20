import sqlite3
p='/bigdata/s0/abk6234/conda_envs/gis_skill_builder/share/proj/proj.db'; c=sqlite3.connect(p)
print(c.execute('select name,sql from sqlite_master where type="table"').fetchall()[:5])