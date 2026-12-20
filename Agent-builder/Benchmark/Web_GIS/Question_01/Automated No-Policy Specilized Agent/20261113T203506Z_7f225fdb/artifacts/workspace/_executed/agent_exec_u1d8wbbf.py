import sqlite3,os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'schools_brooklyn.gpkg'; c=sqlite3.connect(p)
print(c.execute('pragma table_info(schools_brooklyn)').fetchall())
print(c.execute('select count(*) from schools_brooklyn').fetchone())
print('gdal',__import__('shutil').which('ogr2ogr'))
try:
 import geopandas as gpd
 for f in Path(os.environ['AGENT_DATA_DIR']).glob('*.gpkg'):
  g=gpd.read_file(f); print(f.name, g.shape, g.crs, list(g.columns)); print(g.drop(columns='geometry').head(2).to_dict('records'))
except Exception as e: print(type(e).__name__,str(e)[:300])