import sqlite3, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_tx.gpkg')
c=sqlite3.connect(f'file:{p}?mode=ro',uri=True)
print(c.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
for t, in c.execute("select table_name from gpkg_contents where data_type='features'").fetchall():
 print('table',t)
 print(c.execute(f'pragma table_info("{t}")').fetchall())
 print('count',c.execute(f'select count(*) from "{t}"').fetchone())
 print('sample',c.execute(f'select * from "{t}" limit 2').fetchall())
