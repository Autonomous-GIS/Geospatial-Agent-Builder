import os
from pathlib import Path
import geopandas as gpd
w=Path(os.environ['AGENT_WORKSPACE']); x=gpd.read_file(w/'king_tract_demographics.gpkg',layer='king_tract_demographics')
print(x.crs, x.columns.tolist()); print('n',len(x),'geoms',x.geometry.is_valid.all())
