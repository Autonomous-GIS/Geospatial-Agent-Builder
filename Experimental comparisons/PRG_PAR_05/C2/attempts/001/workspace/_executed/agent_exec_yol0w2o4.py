import os, fiona
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'tracts_wa.gpkg'
print(fiona.listlayers(p))
for lyr in fiona.listlayers(p):
 with fiona.open(p,layer=lyr) as s:
  print(lyr,len(s),s.crs,s.schema,s.bounds)
  for ft in list(s)[:2]: print(dict(ft['properties']))