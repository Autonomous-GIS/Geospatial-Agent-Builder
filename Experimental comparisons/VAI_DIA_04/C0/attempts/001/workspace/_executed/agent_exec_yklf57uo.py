import sqlite3,os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
c=sqlite3.connect(p)
print(c.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
for r in c.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns'): print(r)
for t, in c.execute('select table_name from gpkg_contents'):
 print('\n',t, c.execute(f'pragma table_info("{t}")').fetchall()[:20])
 print('count',c.execute(f'select count(*) from "{t}"').fetchone())