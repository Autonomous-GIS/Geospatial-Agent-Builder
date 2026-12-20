import os, shutil
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); W=Path(os.environ['AGENT_WORKSPACE'])
shutil.copy2(D/'brooklyn_park_space_draft.png', W/'brooklyn_park_space_draft.png')
import fiona
for f in D.glob('*.gpkg'):
 print('\nFILE',f.name)
 print(fiona.listlayers(f))
 for ly in fiona.listlayers(f):
  with fiona.open(f,layer=ly) as src:
   print(ly, len(src), src.crs, src.schema)
   print('bounds',src.bounds)
   print('sample', next(iter(src))['properties'])
