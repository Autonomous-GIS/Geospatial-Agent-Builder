import os, geopandas as gpd,pandas as pd
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'tracts_fl.gpkg',rows=3)
print('tract sample',g.crs,g.columns.tolist(),g[['GEOID']].to_string(index=False))
