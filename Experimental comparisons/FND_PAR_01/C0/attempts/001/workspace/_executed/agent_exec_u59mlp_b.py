import sqlite3, os
c=sqlite3.connect(os.environ['AGENT_DATA_DIR']+'/roads_tx.gpkg'); print(c.execute("select name from sqlite_master where type='table' and name like '%rtree%'").fetchall()[:10]);
try:
 import geopandas as gpd, shapely, pyproj
 print('versions',gpd.__version__,shapely.__version__)
except Exception as e: print(type(e),e)
