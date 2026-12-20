import geopandas as gpd, pandas as pd
from pathlib import Path
import os
path=Path(os.environ['AGENT_DATA_DIR'])/'roads_pa.gpkg'
allr=gpd.read_file(path,layer='roads')
d=allr[allr.LINEARID.duplicated(keep=False)].copy()
attrs=['FULLNAME','RTTYP','MTFCC','state_code','county_geoid']
for col in attrs: print(col,'varying duplicate groups',d.groupby('LINEARID')[col].nunique(dropna=False).gt(1).sum())
print('same county duplicate groups',d.groupby('LINEARID').county_geoid.nunique(dropna=False).eq(1).sum())
print('multi county duplicate groups',d.groupby('LINEARID').county_geoid.nunique(dropna=False).gt(1).sum())
print('composite colliding groups',allr.groupby(['LINEARID','county_geoid'],dropna=False).size().gt(1).sum())
res=[]
for key,group in d.groupby('LINEARID',sort=False):
    gs=list(group.geometry)
    res.append((key,len(group),len(set(g.wkb for g in gs)),all(gs[0].equals(g) for g in gs[1:]),group.county_geoid.nunique(), {c:group[c].nunique(dropna=False) for c in attrs}))
rd=pd.DataFrame(res,columns=['LINEARID','n','wkb_n','topoequal','county_n','attr_var'])
print('duplicate groups',len(rd),'same wkb',sum(rd.wkb_n==1),'topologically equal',rd.topoequal.sum(),'geometrically different',sum(~rd.topoequal))
print('groups differing any tested attribute',sum(any(v>1 for v in dic.values()) for dic in rd.attr_var))
print(d.drop(columns='geometry').head(30).to_string(index=False))