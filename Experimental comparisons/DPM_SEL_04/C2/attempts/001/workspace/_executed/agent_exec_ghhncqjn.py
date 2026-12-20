import sqlite3, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'tracts_wa.gpkg'
c=sqlite3.connect(p)
print(c.execute('select table_name from gpkg_contents').fetchall())
print(c.execute('select table_name,identifier,description,srs_id from gpkg_contents').fetchall())
print('metadata tables',c.execute("select name from sqlite_master where type='table' and name like '%metadata%'").fetchall())
