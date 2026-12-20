import geopandas as gpd,os,pandas as pd,numpy as np, shapely
from pyproj import Geod
r=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'roads_wa.gpkg')); c=gpd.read_file(os.path.join(os.environ['AGENT_DATA_DIR'],'counties.geojson'));c=c[c.STATEFP=='53']
# duplicate linearid distribution & exact geometry hashes
print('dup rows',r.LINEARID.duplicated(keep=False).sum(),'extra rows',r.LINEARID.duplicated().sum())
print(r[r.LINEARID.duplicated(False)].groupby('LINEARID').size().value_counts().to_dict())
h=pd.Series([shapely.to_wkb(x,hex=True) for x in r.geometry]); print('exact geom duplicates',h.duplicated().sum(), 'by county records')
print('exact geometry+attrs dup',r.assign(_h=h).duplicated(['_h','county_geoid','FULLNAME','RTTYP','MTFCC']).sum())
