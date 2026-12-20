import geopandas as gpd,os,numpy as np
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
print('sindex type',type(g.sindex).__name__)
try:
 pairs=g.sindex.query(g.geometry,predicate='intersects')
 print('pairs shape',pairs.shape)
except Exception as e: print('query fail',type(e).__name__,str(e)[:300])