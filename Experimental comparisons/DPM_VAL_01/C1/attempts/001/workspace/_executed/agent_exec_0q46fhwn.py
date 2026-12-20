import os, geopandas as gpd, numpy as np, pandas as pd
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); g=gpd.read_file(D/'tracts_fl.gpkg')
gp=g.to_crs(5070)
# candidate intersect pairs using spatial index bulk query
pairs=gp.sindex.query(gp.geometry, predicate='intersects')
i,j=pairs
mask=i<j; i,j=i[mask],j[mask]
print('candidate pairs',len(i))
# calculate overlap area for only intersection candidates
areas=[]
for x,y in zip(i,j):
 areas.append(gp.geometry.iloc[x].intersection(gp.geometry.iloc[y]).area)
areas=np.asarray(areas)
print('overlap area >0',int((areas>0).sum()),'>1m2',int((areas>1).sum()),'>100m2',int((areas>100).sum()),'max',areas.max(initial=0))
ix=np.where(areas>1)[0]
print([(g.GEOID.iloc[i[k]],g.GEOID.iloc[j[k]],float(areas[k])) for k in ix[:15]])
