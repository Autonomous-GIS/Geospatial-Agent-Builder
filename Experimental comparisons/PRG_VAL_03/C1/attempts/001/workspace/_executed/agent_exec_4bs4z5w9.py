import json, os
with open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')) as f: x=json.load(f)
print(x.get('crs'))
import geopandas as gpd
print(gpd.__version__)
import shapely
print(shapely.__version__)