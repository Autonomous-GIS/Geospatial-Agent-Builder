import geopandas as gpd, matplotlib, shapely
print('gpd',gpd.__version__,'mpl',matplotlib.__version__,'shapely',shapely.__version__)
import json
p=json.load(open(__import__('os').environ['AGENT_DATA_DIR']+'/counties.geojson'))
print(p.get('crs')); print([(x['properties']['STATEFP'],x['properties']['NAME']) for x in p['features'][:3]])