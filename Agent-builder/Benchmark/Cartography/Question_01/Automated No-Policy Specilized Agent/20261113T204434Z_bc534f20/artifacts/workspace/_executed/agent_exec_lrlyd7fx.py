from pathlib import Path
import os, json
p=Path(os.getenv('AGENT_DATA_DIR'))
print((p/'nta_population_brooklyn.gpkg.metadata.json').read_text())
import geopandas as gpd
f=gpd.read_file(p/'nta_population_brooklyn.gpkg')
print(f.shape, f.crs)
print(f.columns.tolist())
print(f.head(3).to_string())
