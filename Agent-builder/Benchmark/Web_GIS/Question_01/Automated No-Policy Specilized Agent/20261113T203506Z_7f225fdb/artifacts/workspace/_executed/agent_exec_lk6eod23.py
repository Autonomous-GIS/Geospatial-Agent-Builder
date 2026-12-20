import sqlite3, os
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in base.glob('*.gpkg'):
 c=sqlite3.connect(f)
 print('\n',f.name)
 print(c.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
 for t, in c.execute("select table_name from gpkg_contents"):
  print(t, c.execute(f'pragma table_info("{t}")').fetchall())
  print('count',c.execute(f'select count(*) from "{t}"').fetchone())
  print('sample', c.execute(f'select * from "{t}" limit 2').description)
 c.close()
