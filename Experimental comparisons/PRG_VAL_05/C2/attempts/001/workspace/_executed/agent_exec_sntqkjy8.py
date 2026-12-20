import os
from pathlib import Path
import geopandas as gpd, pandas as pd
from pyproj import Geod
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg',layer='roads')
r['_wkb']=r.geometry.to_wkb()
sizes=r.groupby('_wkb',sort=False).size()
rep=r.loc[~r._wkb.duplicated(),['_wkb','geometry']].set_index('_wkb')
dup=sizes[sizes>1]
geod=Geod(ellps='WGS84')
excess=sum((n-1)*geod.geometry_length(rep.loc[w,'geometry'])/1000 for w,n in dup.items())
fullrepeat=sum(n*geod.geometry_length(rep.loc[w,'geometry'])/1000 for w,n in dup.items())
print('exact geoms',len(dup),'excess copy km',excess,'all length represented by dup geometries km',fullrepeat)
# top duplicates by ids, properties
ix=r[r._wkb.isin(dup.index)].groupby('_wkb',sort=False).head(2).groupby('_wkb',sort=False)
for key,grp in list(ix)[:5]:
 print('group',len(r[r._wkb==key]),grp[['LINEARID','FULLNAME','county_geoid','MTFCC','RTTYP']].to_dict('records'), 'geom',repr(grp.geometry.iloc[0])[:130])