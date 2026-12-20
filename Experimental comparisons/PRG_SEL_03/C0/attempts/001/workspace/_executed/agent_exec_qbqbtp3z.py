import json,os
j=json.load(open(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson')))
for f in j['features']:
 p=f['properties']
 if p.get('NAME')=='Centre' or p.get('GEOID')=='42027': print(p, f['geometry']['type'])
import shapely, pyproj, geopandas
print('versions',shapely.__version__,pyproj.__version__,geopandas.__version__)
