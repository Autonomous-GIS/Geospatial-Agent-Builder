import sqlite3, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'D02_regional.gpkg'
c=sqlite3.connect(p)
for t in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 try:
  rows=c.execute(f'SELECT * FROM {t} LIMIT 4').fetchall()
  print(t, rows)
 except Exception as e: print(t,e)
c.close()