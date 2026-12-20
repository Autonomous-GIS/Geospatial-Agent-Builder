import os
from pathlib import Path
import geopandas as gpd, pandas as pd
from pyproj import Geod
p=Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg'
r=gpd.read_file(p,layer='roads')
r['_wkb']=r.geometry.to_wkb()
g=r.groupby('_wkb',sort=False).filter(lambda x:len(x)>1)
print('duplicate geometry records',len(g),'groups',g._wkb.nunique(),'extra rows',len(g)-g._wkb.nunique())
print(g.groupby('_wkb').size().value_counts().sort_index().to_dict())
print(g.groupby('_wkb').first()[['LINEARID','FULLNAME','county_geoid','MTFCC','RTTYP']].head(10).to_string())
# repeated LINEARID examples
x=r[r.LINEARID.duplicated(keep=False)].sort_values('LINEARID')
print('duplicate IDs',len(x),'groups',x.LINEARID.nunique())
print(x[['LINEARID','FULLNAME','county_geoid','MTFCC','RTTYP']].head(20).to_string(index=False))
