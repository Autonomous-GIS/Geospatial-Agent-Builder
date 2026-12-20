import os
from pathlib import Path
import geopandas as gpd, numpy as np
p=Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'; c=gpd.read_file(p); c=c[c.STATEFP.astype(str).str.zfill(2)=='53'].reset_index(drop=True)
si=c.sindex; pairs=np.asarray(si.query(c.geometry.array,predicate='intersects'))
seen=set(); overlaps=[]
for i,j in pairs.T:
 if i>=j: continue
 a,b=c.geometry.iloc[i],c.geometry.iloc[j]
 x=a.intersection(b)
 if x.area>1e-14:
  overlaps.append((c.GEOID.iloc[i],c.GEOID.iloc[j],x.area))
print('candidate intersect pairs',sum(i<j for i,j in pairs.T),'positive area overlaps > 1e-14 deg2',len(overlaps),'largest',sorted(overlaps,key=lambda x:x[2],reverse=True)[:3])
# totals consistency of results' reported delta rounding
import pandas as pd
r=pd.read_csv(Path(os.environ['AGENT_WORKSPACE'])/'results.csv')
print('row discrepancy identities max', (r.source_minus_clipped_km-(r.source_county_geoid_km-r.mapped_road_km)).abs().max())