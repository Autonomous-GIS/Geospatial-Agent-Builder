from pathlib import Path
import os, pandas as pd, rasterio, sqlite3
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['conestoga_gauge_daily_2021.csv']:
 p=D/f; print(f); print(p.read_text()[:2500])
for f in ['conestoga_outlet.gpkg','H02_regional.gpkg']:
 c=sqlite3.connect(D/f); print('\n',f,c.execute('select table_name,data_type,srs_id from gpkg_contents').fetchall());
 for (t,) in c.execute("select table_name from gpkg_contents where data_type='features'").fetchall():
  print(t,c.execute(f'pragma table_info("{t}")').fetchall())
  print(c.execute(f'select * from "{t}" limit 2').fetchall())
with rasterio.open(D/'H01_lancaster_dem.tif') as r: print('DEM',r.crs,r.bounds,r.res,r.shape,r.nodata,r.dtypes)
