import os, sqlite3, geopandas as gpd
base=os.environ['AGENT_DATA_DIR']
for fn in os.listdir(base):
 if fn.endswith('.gpkg'):
  p=os.path.join(base,fn); con=sqlite3.connect(p)
  print('\nFILE',fn)
  print('layers metadata',con.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
  for (layer,) in con.execute('select table_name from gpkg_contents where data_type="features"'):
   g=gpd.read_file(p,layer=layer)
   print(layer, len(g),g.crs,g.geom_type.value_counts().to_dict(),g.total_bounds)
   print('columns',[(c,str(g[c].dtype)) for c in g.columns if c!='geometry'])
   print(g.drop(columns='geometry').head(4).to_string(index=False))
  con.close()