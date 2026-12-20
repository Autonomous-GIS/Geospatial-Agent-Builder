import os, fiona, json, collections, time, csv, math
import numpy as np, pandas as pd, shapely
from shapely.geometry import shape
from shapely.ops import transform as ops_transform
from shapely.strtree import STRtree
from pyproj import Transformer
base=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
roadpath=os.path.join(base,'roads_wa.gpkg')
features=[]
with fiona.open(roadpath,layer='roads') as src:
 for f in src:
  if f['properties']['county_geoid']=='53033':
   features.append((f.id,dict(f['properties']),shape(f['geometry'])))
cd=json.load(open(os.path.join(base,'counties.geojson')))
counties=[(x['properties']['GEOID'],x['properties']['NAME'],shape(x['geometry'])) for x in cd['features']]
tr=Transformer.from_crs('EPSG:4326','EPSG:32610',always_xy=True)
def proj(g): return ops_transform(tr.transform,g)
polys=[proj(g) for _,_,g in counties]
kingidx=next(i for i,(geoid,_,_) in enumerate(counties) if geoid=='53033')
king=polys[kingidx]; tree=STRtree(polys)
out=[]; t=time.time()
for j,(fid,props,g) in enumerate(features):
 pg=proj(g); total=pg.length
 lengths={}
 for idx in tree.query(pg):
  idx=int(idx); inter=pg.intersection(polys[idx]); ln=inter.length
  if ln>0: lengths[idx]=ln
 klen=lengths.get(kingidx,0.0)
 # fractions are line-length based, exclusive totals can exceed due overlaps along boundary
 frac=klen/total if total else 0.0
 positive={i:v for i,v in lengths.items() if v>1.0}
 if positive:
  maxv=max(positive.values()); winners=[i for i,v in positive.items() if maxv-v<0.01]
  dom='|'.join(sorted(counties[i][0] for i in winners))
 else: dom=''
 others=sorted((i,v) for i,v in positive.items() if i!=kingidx)
 out.append((fid,props,g,total,klen,frac,dom,others,lengths))
 if j and j%20000==0: print('done',j,'elapsed',round(time.time()-t,1))
print('computed',len(out),'sec',round(time.time()-t,1))
fr=np.array([r[5] for r in out]); lengths=np.array([r[3] for r in out]); kl=np.array([r[4] for r in out])
print('fraction quantiles',np.quantile(fr,[0,.001,.01,.05,.1,.5,.9,.99,1]))
print('total length km',lengths.sum()/1000,'mapped King km',kl.sum()/1000,'outside calculated km',(lengths-kl).sum()/1000)
print('match thresholds', {x:int((fr>=x).sum()) for x in [.999,.99,.95,.9,.5,.01]},'zero',int((fr==0).sum()))
print('dominant not King counts',collections.Counter(r[6] for r in out if r[6] and r[6]!='53033').most_common(20))
print('nonking records examples')
for r in sorted([r for r in out if r[5]<.99],key=lambda r:r[5])[:10]:
 print(r[0],r[1]['LINEARID'],r[1]['FULLNAME'],round(r[3],1),round(r[4],1),round(r[5],4),r[6],[(counties[i][0],round(v,1)) for i,v in r[7]])