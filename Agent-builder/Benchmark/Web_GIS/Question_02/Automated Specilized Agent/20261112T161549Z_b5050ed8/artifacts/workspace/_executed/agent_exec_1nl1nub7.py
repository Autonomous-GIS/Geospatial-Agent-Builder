import sqlite3, os
from pathlib import Path
for p in Path(os.environ['AGENT_DATA_DIR']).glob('*.gpkg'):
 c=sqlite3.connect(p)
 print('\n',p.name)
 for table in ['gpkg_contents','gpkg_spatial_ref_sys','gpkg_metadata','gpkg_metadata_reference']:
  try:
   rows=c.execute(f'SELECT * FROM {table}').fetchmany(3)
   print(table, rows[:2])
  except Exception: pass
 c.close()
