import sqlite3,os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'tracts_az.gpkg'; c=sqlite3.connect(p)
for tbl in ['gpkg_contents','gpkg_spatial_ref_sys','gpkg_geometry_columns']:
 print(tbl)
 cur=c.execute('select * from '+tbl); print([d[0] for d in cur.description]); print(cur.fetchall()[:5])
