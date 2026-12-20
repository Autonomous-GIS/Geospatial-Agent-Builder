import os, geopandas as gpd, pandas as pd
from pathlib import Path
r=gpd.read_file(Path(os.environ['AGENT_DATA_DIR'])/'roads_wa.gpkg')
g=r[r.LINEARID.duplicated(keep=False)].copy()
print('dupe grouped',g.LINEARID.nunique(),'extra rows',len(g)-g.LINEARID.nunique())
print(g.groupby('LINEARID').size().value_counts().to_dict())
print('identical geom counts',sum(g.geometry.duplicated()), 'dups same attrs groups sample')
for lid,grp in g.groupby('LINEARID'):
 if len(grp)>1:
  print(lid,grp[['county_geoid','FULLNAME','RTTYP','MTFCC']].to_dict('records'),'samegeom',grp.geometry.iloc[0].equals(grp.geometry.iloc[1]));
  if lid != g.LINEARID.iloc[0]: break
