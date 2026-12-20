import os, json, pandas as pd, geopandas as gpd, rasterio, sqlite3
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']);ws=Path(os.environ['AGENT_WORKSPACE'])
print('outputs',[(n,(ws/n).exists(),(ws/n).stat().st_size if (ws/n).exists() else None) for n in ['results.csv','decision_note.md','analysis.py']])
print('csv',pd.read_csv(ws/'results.csv').to_string(index=False))
print('note words',len((ws/'decision_note.md').read_text().split()),'note:',(ws/'decision_note.md').read_text())
with rasterio.open(root/'landcover_az.tif') as r: print('raster metadata',r.crs,r.res,r.nodata,r.tags(),r.tags(1),r.bounds)
con=sqlite3.connect(root/'tracts_az.gpkg'); print('gpkg metadata tables',con.execute("select name from sqlite_master where type='table'").fetchall());
for table in ['gpkg_contents','gpkg_metadata','gpkg_metadata_reference']:
 try: print(table,con.execute('select * from '+table+' limit 3').fetchall())
 except Exception as e: print(table,type(e).__name__)
con.close()
print('state outputs',json.loads((ws/'skill_task_state.json').read_text())['validation'])