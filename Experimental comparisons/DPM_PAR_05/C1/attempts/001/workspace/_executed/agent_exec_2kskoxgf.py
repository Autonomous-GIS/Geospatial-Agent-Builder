import pandas as pd, numpy as np, json
from pathlib import Path
from shapely.geometry import shape, Point
from pyproj import Transformer
from scipy.spatial.distance import cdist
root=Path('/tmp/gis_run_vg21aj75/input')
df=pd.read_csv(root/'hospitals.csv'); s=df[(df.state.astype(str).str.upper()=='WA')&(df.county.astype(str).str.casefold()=='king')&(df.status.astype(str).str.upper()=='OPEN')].copy().reset_index(drop=False).rename(columns={'index':'src_index'})
b=pd.to_numeric(s.beds,errors='coerce')
print('open',len(s),'known',b.notna().sum(),'unknown',b.isna().sum(),'zeros',(b==0).sum(),'sum',b.sum(),'knownmean',b.mean(),'zero mean',b.fillna(0).mean(),'med',b.median())
tr=Transformer.from_crs(4326,32610,always_xy=True); x,y=tr.transform(s.longitude,s.latitude); D=cdist(np.c_[x,y],np.c_[x,y])
for t in [0,100,250]:
 par=list(zip(*np.where(np.triu(D<=t,k=1)))) if t else []
 # union-find
 parent=list(range(len(s)))
 def find(a):
  while parent[a]!=a: parent[a]=parent[parent[a]];a=parent[a]
  return a
 for i,j in par:
  a,c=find(i),find(j); parent[a]=c
 groups={}
 for i in range(len(s)): groups.setdefault(find(i),[]).append(i)
 grp=list(groups.values()); sums=[b.iloc[g].sum(min_count=1) for g in grp]
 print(t,'groups',len(grp),'group sizes',sorted([len(g) for g in grp],reverse=True),'sum',sum(b.fillna(0)),'cluster knownsum avg (known clusters)',np.nanmean(sums),'all-cluster fillzero avg',np.nansum(sums)/len(grp),'known clusters',sum(pd.notna(v) for v in sums),'clusters missing only',sum(pd.isna(v) for v in sums))
# boundary check
geo=json.load(open(root/'counties.geojson'))
features=[f for f in geo['features'] if f['properties'].get('GEOID')=='53033']
print('county feature',len(features), features[0]['properties'] if features else None)
if features:
 geom=shape(features[0]['geometry']); print('geom bounds',geom.bounds,'covers',sum(geom.covers(Point(lon,lat)) for lon,lat in zip(s.longitude,s.latitude)))
