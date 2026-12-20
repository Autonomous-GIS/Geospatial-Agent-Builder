import os,json
from shapely.geometry import shape
p=os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'); g=json.load(open(p)); f=[x for x in g['features'] if x['properties'].get('GEOID')=='48201']; print(len(f), f[0]['properties'] if f else None); print(shape(f[0]['geometry']).bounds if f else None)
import geopandas,matplotlib,pyproj,scipy
print('versions',geopandas.__version__,matplotlib.__version__,pyproj.__version__,scipy.__version__)