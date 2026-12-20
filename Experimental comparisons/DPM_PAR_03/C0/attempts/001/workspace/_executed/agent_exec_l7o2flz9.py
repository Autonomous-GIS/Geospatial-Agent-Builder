import os
from pathlib import Path
p=Path(os.environ['AGENT_WORKSPACE'])/'results.csv'
print(p.read_text().splitlines()[0]); print(p.read_text().splitlines()[1][:100])
import geopandas as gpd,pandas as pd
D=Path(os.environ['AGENT_DATA_DIR']);g=gpd.read_file(D/'tracts_az.gpkg',layer='tracts')
print(g[['STATEFP','COUNTYFP','TRACTCE','GEOID']].dtypes.to_string());print(g[g.COUNTYFP.astype(str).str.zfill(3)=='021'][['STATEFP','COUNTYFP','TRACTCE','GEOID']].head(1).to_string(index=False))