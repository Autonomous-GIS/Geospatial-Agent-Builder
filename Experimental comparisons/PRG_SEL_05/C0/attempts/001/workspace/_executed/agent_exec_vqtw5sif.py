import geopandas as gpd, shapely, pathlib, os, time, numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(r/'tracts_wa.gpkg',layer='tracts',where="COUNTYFP='033'")
roads=gpd.read_file(r/'roads_wa.gpkg',layer='roads')
print(len(t), len(roads),roads.geometry.isna().sum(),roads.geometry.is_empty.sum(), t.GEOID.nunique())
# bounds target and road counts county
print(t.total_bounds, roads.total_bounds)
print('kingcounty roads', (roads.county_geoid=='53033').sum())