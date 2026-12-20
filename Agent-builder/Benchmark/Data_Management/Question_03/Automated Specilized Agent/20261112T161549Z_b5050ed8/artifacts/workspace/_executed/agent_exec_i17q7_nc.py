import os,geopandas as gpd
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])/'nta_brooklyn.gpkg'
try:
 g=gpd.read_file(p,layer='nta_brooklyn',fid_as_index=True)
 print(g.index.name,g.index[:5].tolist(),g.columns.tolist()[:5],len(g))
except Exception as e: print(type(e).__name__,e)
