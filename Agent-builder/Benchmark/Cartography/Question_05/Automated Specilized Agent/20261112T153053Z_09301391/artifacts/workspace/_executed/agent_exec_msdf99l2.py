import os,geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'park_property_area_nta.gpkg').to_crs('EPSG:2263')
print(g.groupby('boroname').geometry.apply(lambda x:x.unary_union.bounds))
print(g.dissolve('boroname').geometry.representative_point().apply(lambda p:(round(p.x),round(p.y))))
