# sensitivity calculations: exclude pedestrian-walkway features; compare Rook weights
import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
from libpysal.weights import Rook
from esda import Moran_BV
from scipy.stats import pearsonr
base=Path(os.environ['AGENT_DATA_DIR'])
t=gpd.read_file(base/'tracts_pa.gpkg',where="STATEFP = '42' AND COUNTYFP = '027'").sort_values('GEOID').reset_index(drop=True).to_crs('EPSG:26918')
r=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027'").to_crs('EPSG:26918')
print(r.MTFCC.value_counts().sort_index().to_dict())
# road line total and walkway S1710 lengths within Centre tracts
from shapely.strtree import STRtree
sidx=r.sindex
calc={}
for label, rr in [('all',r),('nonwalk',r[r.MTFCC!='S1710'])]:
 idx=rr.sindex; totals=[]
 for geom in t.geometry:
  cand=np.asarray(list(idx.query(geom,predicate='intersects')),int)
  totals.append(sum(rr.geometry.iloc[i].intersection(geom).length for i in cand))
 calc[label]=np.array(totals)
print('walk lengths km',calc['all'].sum()/1000,calc['nonwalk'].sum()/1000,'diff%',(calc['all'].sum()-calc['nonwalk'].sum())/calc['all'].sum()*100)
acs=pd.read_csv(base/'acs_pa.csv',dtype={'GEOID':str}); acs=acs[acs.GEOID.str.startswith('42027')].sort_values('GEOID').reset_index(drop=True)
land=t.ALAND.to_numpy()/1e6; pop=acs.total_population_est.to_numpy(); popd=pop/land
for lbl,ll in calc.items():
 rd=ll/1000/land
 print(lbl,'pearson',pearsonr(rd,popd),'logpearson',pearsonr(np.log(rd),np.log(popd)))
 if lbl=='all': rd0=rd
 else:
  from libpysal.weights import Queen
  w=Queen.from_dataframe(t,ids=t.GEOID.tolist(),use_index=False);w.transform='r'
  print('changed road density maxabs',np.max(abs(rd-rd0)))
wr=Rook.from_dataframe(t,ids=t.GEOID.tolist(),use_index=False)
print('rook islands/components/degree',wr.islands,wr.n_components,min(wr.cardinalities.values()),np.median(list(wr.cardinalities.values())),max(wr.cardinalities.values()))
wr.transform='r'
for s,(x,y) in enumerate([(rd0,popd),(popd,rd0)]):
 np.random.seed(202510+s); m=Moran_BV(x,y,wr,permutations=9999); print('rook bv',s,m.I,m.p_sim,np.mean(m.sim))