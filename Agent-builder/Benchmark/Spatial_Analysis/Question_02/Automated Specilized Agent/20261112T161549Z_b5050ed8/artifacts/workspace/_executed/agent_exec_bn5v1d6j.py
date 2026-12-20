import os,json,glob
from pathlib import Path
import geopandas as gpd
p=os.environ['AGENT_DATA_DIR']
for f in glob.glob(p+'/*'):
 print('\nFILE',os.path.basename(f),os.path.getsize(f))
 if f.endswith('.json'): print(open(f).read()[:7000]); continue
 try:
  import pyogrio
  print(pyogrio.list_layers(f))
  for layer in pyogrio.list_layers(f)[:,0]:
   g=gpd.read_file(f,layer=layer)
   print(layer, len(g),g.crs, list(g.columns),g.head(3).drop(columns='geometry').to_dict('records'))
 except Exception as e: print(type(e),e)