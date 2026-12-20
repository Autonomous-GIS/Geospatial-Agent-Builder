import os,geopandas as gpd
from pathlib import Path
g=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson')
print(g[g.GEOID=='48453'][['GEOID','NAME','STATEFP']].to_string(index=False)); print(g.NAME[g.NAME.str.contains('Travis',case=False)].tolist())