import fiona, sqlite3, json, os
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg'
print(fiona.listlayers(p))
for layer in fiona.listlayers(p):
 with fiona.open(p,layer=layer) as s:
  print(layer, len(s), s.schema, s.crs)
