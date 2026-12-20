import os, geopandas as gpd, pyogrio, sqlite3
p=os.environ['AGENT_DATA_DIR']+'/roads_pa.gpkg'
print(gpd.read_file(p, rows=3).to_string()); print('crs', gpd.read_file(p, rows=1).crs)
con=sqlite3.connect(p); print(con.execute('select table_name,srs_id from gpkg_contents').fetchall()); print(con.execute('pragma table_info(roads)').fetchall()); print(con.execute('select count(*) from roads').fetchone())