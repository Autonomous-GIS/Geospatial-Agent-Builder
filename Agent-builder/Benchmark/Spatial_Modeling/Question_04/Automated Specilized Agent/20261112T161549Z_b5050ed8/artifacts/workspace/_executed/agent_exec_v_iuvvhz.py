import sqlite3,os
for f in ['pm25_candidate_a.gpkg','pm25_candidate_b.gpkg','pm25_2024_eligible_monitors.gpkg']:
 c=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],f)); tables=[r[0] for r in c.execute("select name from sqlite_master where type='table'")]
 print(f,'metadata_tables',[t for t in tables if 'metadata' in t.lower()])
 if 'gpkg_metadata' in tables:
  print(c.execute('select * from gpkg_metadata').fetchall())
 c.close()