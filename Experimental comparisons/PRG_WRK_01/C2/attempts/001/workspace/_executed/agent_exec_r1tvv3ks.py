import geopandas as gpd, pandas as pd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(r/'counties.geojson'); print(g[g.STATEFP=='12'][['GEOID','STATEFP','COUNTYFP','NAME']].head().to_string(index=False))
