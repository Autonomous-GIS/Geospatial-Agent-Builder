import json, os, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in root.glob('*.metadata.json'):
 print(f.name, f.read_text())
for f in root.glob('*.gpkg'):
 print('\n', f.name, gpd.list_layers(f))
 d=gpd.read_file(f)
 print(d.shape, d.crs, list(d.columns))
 print(d.head(2).to_string())