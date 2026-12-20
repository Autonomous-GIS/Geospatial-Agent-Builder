import geopandas as gpd, fiona, os, time, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
c=gpd.read_file(base/'counties.geojson')
print('counties',len(c),'states',c.STATEFP.nunique(),'WA',len(c[c.STATEFP=='53']))
print('WA names',c[c.STATEFP=='53'][['GEOID','NAME']].sort_values('NAME').to_dict('records'))
print('county crs',c.crs,'invalid',(~c.geometry.is_valid).sum(),'null',c.geometry.isna().sum())
print('deps')
import shapely, pyproj, pandas as pd
print('gpd',gpd.__version__,'shapely',shapely.__version__,'pyproj',pyproj.__version__,'pandas',pd.__version__)
with fiona.open(base/'roads_wa.gpkg',layer='roads') as src:
 print('roads count',len(src),'crs',src.crs,'schema',src.schema,'bounds',src.bounds)
