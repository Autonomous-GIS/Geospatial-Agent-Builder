import geopandas as gpd, os
from pathlib import Path
R=Path(os.environ['AGENT_DATA_DIR'])
tract=gpd.read_file(R/'tracts_az.gpkg',layer='tracts')
print(tract.head(2).to_string())
roads=gpd.read_file(R/'roads_az.gpkg',layer='roads',rows=5)
print(roads.to_string())
