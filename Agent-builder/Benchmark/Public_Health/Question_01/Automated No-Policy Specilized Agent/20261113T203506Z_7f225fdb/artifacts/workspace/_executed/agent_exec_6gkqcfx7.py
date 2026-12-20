import os, glob
for f in glob.glob(os.environ['AGENT_DATA_DIR']+'/*'):
 print(os.path.basename(f), os.path.getsize(f))
try:
 import fiona
 gp=os.path.join(os.environ['AGENT_DATA_DIR'],'places_tracts_brooklyn.gpkg')
 print('layers',fiona.listlayers(gp))
 for layer in fiona.listlayers(gp):
  with fiona.open(gp,layer=layer) as s: print(layer,len(s),s.schema,s.crs)
except Exception as e: print(type(e).__name__,e)
