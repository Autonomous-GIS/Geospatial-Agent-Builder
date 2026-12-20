import os,sqlite3,json
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in D.glob('*.gpkg'):
 con=sqlite3.connect(f)
 tabs=con.execute("select table_name,data_type,srs_id from gpkg_contents").fetchall()
 print('\n',f.name,tabs)
 for t,typ,srs in tabs:
  if typ=='features':
   print('table',t)
   print('cols',con.execute(f'pragma table_info("{t}")').fetchall())
   print('rows',con.execute(f'select count(*) from "{t}"').fetchone())
 con.close()
meta=D/'nta_population_brooklyn.gpkg.metadata.json'
print('\nMETADATA',meta.read_text())