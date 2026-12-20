import sqlite3, os
base=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(base):
 if fn.endswith('.gpkg'):
  c=sqlite3.connect(os.path.join(base,fn))
  tabs=[r[0] for r in c.execute("select name from sqlite_master where type='table'")]
  print('\n',fn,tabs)
  for tab in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
   if tab in tabs:
    try:
     rows=c.execute('select * from '+tab).fetchall()
     print(tab,rows[:5])
    except Exception as e: print(e)
  c.close()