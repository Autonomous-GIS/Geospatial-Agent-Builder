import pyogrio, geopandas as gpd, os
from pathlib import Path
R=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(R/'tracts_az.gpkg',where="COUNTYFP = '005'")
print('tracts',len(t), t.GEOID.tolist()[:4], t.total_bounds)
print('roads fields values')
import sqlite3
con=sqlite3.connect(R/'roads_az.gpkg')
print(con.execute('select county_geoid,count(*) from roads group by county_geoid order by count(*) desc limit 10').fetchall())
print(con.execute('select RTTYP,count(*) from roads group by RTTYP').fetchall())
con.close()
