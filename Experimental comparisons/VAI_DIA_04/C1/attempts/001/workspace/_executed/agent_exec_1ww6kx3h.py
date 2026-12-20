import fiona, os, sqlite3, json
p=os.path.join(os.environ['AGENT_DATA_DIR'],'roads_pa.gpkg')
print(fiona.listlayers(p))
for l in fiona.listlayers(p):
 with fiona.open(p,layer=l) as c: print(l, len(c), c.crs, c.schema)
c=sqlite3.connect(p)
print(c.execute('select table_name,srs_id from gpkg_contents').fetchall())
