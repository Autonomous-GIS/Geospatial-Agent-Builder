import os, shutil
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE']); d=Path(os.environ['AGENT_DATA_DIR'])
shutil.copy2(d/'brooklyn_park_space_draft.png',w/'brooklyn_park_space_draft.png')
try:
 import fiona
 for fn in ['park_property_area_nta.gpkg','park_space_draft_map.gpkg']:
  print(fn, fiona.listlayers(d/fn))
  for layer in fiona.listlayers(d/fn):
   with fiona.open(d/fn,layer=layer) as s: print(layer,len(s),s.schema,s.crs)
except Exception as e: print(type(e).__name__,e)
