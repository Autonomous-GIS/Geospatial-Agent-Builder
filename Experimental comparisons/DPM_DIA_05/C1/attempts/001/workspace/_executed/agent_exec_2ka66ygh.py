import json, sqlite3, os
from pathlib import Path
import fiona
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'
with fiona.open(p) as s:
 print(s.crs, len(s), s.schema)
 for f in s:
  pr=dict(f['properties'])
  if 'King' in str(pr): print(pr)
# SQLite values
con=sqlite3.connect(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg')
print(con.execute('select state_code,county_geoid,count(*) from roads group by 1,2 order by 1,2').fetchall()[:20])
print(con.execute('select min(LINEARID),count(distinct LINEARID),count(*) from roads where county_geoid="53033"').fetchone())
