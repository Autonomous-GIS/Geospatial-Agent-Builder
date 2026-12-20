import os, sqlite3, json
from pathlib import Path
from collections import Counter
root=Path(os.environ['AGENT_DATA_DIR']); db=sqlite3.connect(root/'roads_pa.gpkg')
print(db.execute('pragma table_info(roads)').fetchall())
print('count',db.execute('select count(*) from roads').fetchone())
print('sample',db.execute('select * from roads limit 3').fetchall().__str__()[:1800])
js=json.loads((root/'counties.geojson').read_text())
for f in js['features']:
 p=f['properties']
 if p['NAME']=='Centre' and p['STATEFP']=='42': print('centre',p, f['id'])
