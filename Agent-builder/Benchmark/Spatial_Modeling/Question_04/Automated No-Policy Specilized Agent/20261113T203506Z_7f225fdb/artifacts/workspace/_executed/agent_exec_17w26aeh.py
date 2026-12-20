import os, geopandas as gpd, numpy as np, pandas as pd, sqlite3
from shapely.geometry import MultiPoint
D=os.environ['AGENT_DATA_DIR']; paths=[os.path.join(D,x) for x in os.listdir(D) if x.endswith('.gpkg')]
for p in paths:
 con=sqlite3.connect(p)
 print(os.path.basename(p),pd.read_sql_query('select table_name,data_type,identifier,srs_id,min_x,min_y,max_x,max_y from gpkg_contents',con).to_dict('records'))
 # metadata table presence
 print('tables',pd.read_sql_query("select name from sqlite_master where type='table'",con).name.tolist())
 con.close()
a=gpd.read_file(paths[0]);
