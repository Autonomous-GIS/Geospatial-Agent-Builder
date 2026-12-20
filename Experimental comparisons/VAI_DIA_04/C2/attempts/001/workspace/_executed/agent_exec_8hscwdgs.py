import os, json, sqlite3, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); gp=root/'roads_pa.gpkg'
con=sqlite3.connect(gp)
print('contents',con.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall())
print('geometry',con.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns').fetchall())
print('tables',con.execute("select name from sqlite_master where type='table'").fetchall())
print('county preview', (root/'counties.geojson').read_text()[:700])
