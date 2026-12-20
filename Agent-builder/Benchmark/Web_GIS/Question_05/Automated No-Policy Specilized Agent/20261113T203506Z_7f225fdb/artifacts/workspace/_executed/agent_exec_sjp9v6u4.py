import geopandas as gpd, os, json, math, pandas as pd
from pathlib import Path
D=os.environ['AGENT_DATA_DIR'];W=Path(os.environ['AGENT_WORKSPACE'])
def norm(x):
 if x is None: return None
 if isinstance(x,(pd.Timestamp,)): return str(x)
 try:
  if pd.isna(x): return None
 except: pass
 if hasattr(x,'item'): return x.item()
 return x
for key,fn in [('parks','park_property_footprints_nyc.gpkg'),('schools','schools_brooklyn.gpkg'),('neighborhoods','nta_brooklyn.gpkg')]:
 src=gpd.read_file(os.path.join(D,fn)); out=json.loads((W/f'{key}.geojson').read_text()); mis=0; examples=[]
 for i,(_,r) in enumerate(src.iterrows()):
  got=out['features'][i]['properties']
  for c in src.columns:
   if c=='geometry':continue
   a=norm(r[c]); b=got.get(c)
   if a!=b:
    # pandas timestamps in fiona source converted date string usually
    if str(a)==str(b):continue
    mis+=1
    if len(examples)<2:examples.append((c,a,b))
 print(key,'property value discrepancies',mis,examples)
