import os, geopandas as gpd, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(D/'nta_bronx.gpkg')
print(g[['nta2020','ntaname','boroname','countyfips','ntatype']].to_string(index=False))