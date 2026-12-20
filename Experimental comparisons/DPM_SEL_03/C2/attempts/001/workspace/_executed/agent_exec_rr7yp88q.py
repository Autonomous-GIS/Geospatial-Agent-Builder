import geopandas as gpd, numpy as np, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR']); r=gpd.read_file(root/'roads_pa.gpkg'); c=gpd.read_file(root/'counties.geojson'); p=c.loc[c.GEOID=='42027'].geometry.iloc[0]
index=set(r.sindex.query(p,predicate='intersects').tolist())
direct=set(r.index[r.geometry.intersects(p)].tolist())
print(len(index),len(direct),len(index&direct),len(index-direct),len(direct-index))