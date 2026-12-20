import geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR']); c=gpd.read_file(r/'counties.geojson'); print(c[c.GEOID=='42027'][['GEOID','NAME']].to_string(index=False)); print(c.STATEFP.value_counts().head().to_dict())