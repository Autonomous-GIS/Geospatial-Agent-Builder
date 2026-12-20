import geopandas as gpd, matplotlib, pandas as pd
print('gpd',gpd.__version__,'mpl',matplotlib.__version__)
import json,os
f=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
print('crs',f.get('crs'))
print('WA sample',next(x['properties'] for x in f['features'] if x['properties']['STATEFP']=='53'))