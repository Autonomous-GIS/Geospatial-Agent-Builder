import sqlite3,os
for f in os.listdir(os.environ['AGENT_DATA_DIR']):
 if f.endswith('.gpkg'):
  c=sqlite3.connect(os.path.join(os.environ['AGENT_DATA_DIR'],f)); print('\n'+f)
  print(c.execute("select table_name,data_type,identifier,srs_id from gpkg_contents").fetchall())
  for table in ['gpkg_metadata','gpkg_metadata_reference']:
   try:
    rows=c.execute('select * from '+table+' limit 3').fetchall(); print(table,rows[:1])
   except: pass
  c.close()