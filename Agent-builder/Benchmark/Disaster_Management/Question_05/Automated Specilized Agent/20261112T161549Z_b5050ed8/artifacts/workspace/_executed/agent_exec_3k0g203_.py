import fiona, os
from pathlib import Path
for fn in Path(os.environ['AGENT_DATA_DIR']).glob('*'):
 print('\nFILE',fn.name)
 try:
  print('layers',fiona.listlayers(fn))
  for lyr in fiona.listlayers(fn):
   with fiona.open(fn,layer=lyr) as s:
    print(' layer',lyr,'count',len(s),'crs',s.crs,'bounds',s.bounds,'schema',s.schema)
    for i,feat in enumerate(s):
     if i>=2: break
     print(' sample properties',dict(feat['properties']))
 except Exception as e: print('ERROR',repr(e))