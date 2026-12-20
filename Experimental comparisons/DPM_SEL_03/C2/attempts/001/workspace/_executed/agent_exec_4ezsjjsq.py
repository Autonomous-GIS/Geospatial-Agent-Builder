import geopandas as gpd,os
from pathlib import Path
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_pa.gpkg'); c=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson');
rp=r.to_crs(26918); cp=c[c.GEOID.eq('42027')].to_crs(26918).geometry.iloc[0]
idx=rp.sindex.query(cp,predicate='intersects')
print(len(idx))