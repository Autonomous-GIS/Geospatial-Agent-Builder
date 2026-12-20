import geopandas as gpd,pandas as pd,numpy as np,os
from pathlib import Path
from libpysal.weights import Queen
from esda import Moran_BV
base=Path(os.environ['AGENT_DATA_DIR']); t=gpd.read_file(base/'tracts_pa.gpkg',where="STATEFP = '42' AND COUNTYFP = '027'").sort_values('GEOID').reset_index(drop=True); t['GEOID']=t.GEOID.astype(str); tp=t.to_crs('EPSG:26918')
r=gpd.read_file(base/'roads_pa.gpkg',where="county_geoid = '42027' and MTFCC != 'S1710'").to_crs('EPSG:26918')
idx=r.sindex; ls=[]
for geom in tp.geometry:
 ix=list(idx.query(geom,predicate='intersects')); ls.append(sum(r.geometry.iloc[i].intersection(geom).length for i in ix))
a=pd.read_csv(os.environ['AGENT_DATA_DIR']+'/acs_pa.csv',dtype={'GEOID':str});a=a[a.GEOID.str.startswith('42027')].sort_values('GEOID')
rd=np.array(ls)/1000/(t.ALAND.to_numpy()/1e6); pop=a.total_population_est.to_numpy()/(t.ALAND.to_numpy()/1e6)
w=Queen.from_dataframe(t,ids=t.GEOID.tolist(),use_index=False);w.transform='r'
for i,(x,y) in enumerate([(rd,pop),(pop,rd)]):
 np.random.seed(202520+i); s=Moran_BV(x,y,w,permutations=9999); print(s.I,s.p_sim)
