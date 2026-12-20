import os,geopandas as gpd
from pathlib import Path
p=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'nta_brooklyn.gpkg')
print(p.columns.tolist()); print(p.head(1).to_string())