import os, sqlite3, json, geopandas as gpd, pandas as pd, fiona, numpy as np
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE']); data=Path(os.environ['AGENT_DATA_DIR'])
print('inputs',[(p.name,p.stat().st_size) for p in data.iterdir() if p.is_file()])
print('outputs',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.name in ['roads_reviewed.gpkg','audit.csv','decision_note.md','analysis.py','analysis_summary.json']])
print('note:\n', (ws/'decision_note.md').read_text())
con=sqlite3.connect(data/'roads_wa.gpkg')
print('metadata tables',con.execute("select name from sqlite_master where type='table' and name like '%metadata%'").fetchall())
print('contents',con.execute('select table_name,data_type,identifier,description,srs_id from gpkg_contents').fetchall())
