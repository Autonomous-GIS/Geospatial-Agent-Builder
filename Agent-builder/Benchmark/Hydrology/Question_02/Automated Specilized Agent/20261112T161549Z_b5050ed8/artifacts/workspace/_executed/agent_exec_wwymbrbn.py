import os, pandas as pd
p=os.path.join(os.environ['AGENT_DATA_DIR'],'hydrology_storm_scenario.csv')
print(open(p).read())
g=os.path.join(os.environ['AGENT_DATA_DIR'],'H02_regional.gpkg')
try:
 import fiona
 print(fiona.listlayers(g))
 for l in fiona.listlayers(g):
  with fiona.open(g,layer=l) as src: print(l,len(src),src.schema,src.crs)
except Exception as e: print(type(e).__name__,e)