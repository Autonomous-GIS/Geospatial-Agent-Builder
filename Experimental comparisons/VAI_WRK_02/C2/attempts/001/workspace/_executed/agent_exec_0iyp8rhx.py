import os, pathlib, numpy as np, rasterio, json, math
from scipy.spatial import cKDTree
from collections import Counter
from pyproj import Transformer
ws=pathlib.Path(os.environ['AGENT_WORKSPACE']); p=ws/'joint_coverage.tif'
with rasterio.open(p) as s:
 print('output',s.crs,s.width,s.height,s.count,s.dtypes,s.nodata,s.transform,s.bounds,s.block_shapes,s.tags())
 arr=[]
 for r in range(0,s.height,512):
  a=s.read(1,window=((r,min(r+512,s.height)),(0,s.width)))
  vals,cnts=np.unique(a,return_counts=True)
  print('chunk',r,dict(zip(vals.tolist(),cnts.tolist()))) if r==0 else None
  if np.any(a==0):
   rr,cc=np.where(a==0); arr.extend(zip(rr+r,cc))
 coords=np.asarray(arr,dtype=np.int32)
 print('gap coords',coords.shape)
 if len(coords):
  tree=cKDTree(coords); pairs=tree.query_pairs(r=1.42,output_type='ndarray')
  par=np.arange(len(coords))
  def find(x):
   while par[x]!=x:
    par[x]=par[par[x]]; x=par[x]
   return x
  for u,v in pairs:
   ru,rv=find(int(u)),find(int(v))
   if ru!=rv: par[ru]=rv
  groups={}
  for i,xy in enumerate(coords): groups.setdefault(find(i),[]).append(xy)
  summary=[]
  t=s.transform; inv=Transformer.from_crs(s.crs,'EPSG:4326',always_xy=True)
  for g in sorted(groups.values(),key=len,reverse=True)[:12]:
   z=np.asarray(g); rmin,cmin=z.min(0); rmax,cmax=z.max(0); cr,cc=z.mean(0)
   x,y=t*(cc+.5,cr+.5); lon,lat=inv.transform(x,y)
   summary.append({'n':len(z),'r':[int(rmin),int(rmax)],'c':[int(cmin),int(cmax)],'center_lonlat':[lon,lat],'area_km2_cells':len(z)*900/1e6})
  print('component_count',len(groups),'top',summary)
print('metrics')
N=53686665; lc=53679359; ev=53679438; j=53678910
for name,n in [('landcover',lc),('elevation',ev),('joint',j)]: print(name,n,n/N*100,n*900/1e6,'missing',N-n)
print('pixel denominator area km2',N*.0009)
