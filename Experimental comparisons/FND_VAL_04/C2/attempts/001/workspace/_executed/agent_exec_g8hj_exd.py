import geopandas as gpd, os, json
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
for f in ['roads_wa.gpkg','tracts_wa.gpkg','counties.geojson']:
 p=root/f
 print('\n',f)
 try: print(gpd.list_layers(p))
 except Exception as e: print('layers error',e)
