import geopandas as gpd, numpy as np, os
from pathlib import Path
from libpysal.weights import Queen,Rook,KNN
from esda import Moran
root=Path(os.environ['AGENT_DATA_DIR']);g=gpd.read_file(root/'tracts_az.gpkg');g=g[(g.STATEFP=='04')&(g.COUNTYFP=='021')].copy().reset_index(drop=True)
# Recompute land shares
import rasterio
from rasterio.mask import mask
with rasterio.open(root/'landcover_az.tif') as r:
 g=g.to_crs(r.crs)
 pairs=[]
 for geom in g.geometry:
  a=mask(r,[geom],crop=True,filled=True,nodata=0,all_touched=False)[0][0]
  land=(a!=0)&(a!=11); dev=np.isin(a,[21,22,23,24]);pairs.append((int(land.sum()),int(dev.sum())))
ids=g.GEOID.tolist(); x=np.array([d/l for l,d in pairs]); n=len(x)
q=Queen.from_dataframe(g,ids=ids,silence_warnings=True); rook=Rook.from_dataframe(g,ids=ids,silence_warnings=True)
kn=KNN.from_dataframe(g,ids=ids,k=4); nbr={i:set(kn.neighbors[i]) for i in ids}
for i in ids:
 for j in list(nbr[i]): nbr[j].add(i)
from libpysal.weights import W
sym=W({i:sorted(v) for i,v in nbr.items()},id_order=ids,silence_warnings=True)
print('graph check',[(name,w.n_components,len(w.islands),w.nonzero) for name,w in [('queen',q),('rook',rook),('knn4_union',sym)]])
for name,w in [('queen',q),('rook',rook),('knn4_union',sym)]:
 w.transform='R'
 m=Moran(x,w,permutations=9999,two_tailed=True)
 sim=np.asarray(m.sim); exp=-1/(n-1)
 pr=(np.count_nonzero(sim>=m.I)+1)/(len(sim)+1)
 pt=(np.count_nonzero(np.abs(sim-exp)>=abs(m.I-exp))+1)/(len(sim)+1)
 print(name,'I',m.I,'EI',m.EI,'permmean',sim.mean(),'p_sim_esda',m.p_sim,'p_right',pr,'p_two',pt,'z_sim',m.z_sim,'p_norm',m.p_norm)
