import os,pandas as pd,geopandas as gpd,numpy as np
from libpysal.weights import Queen,Rook
base=os.environ['AGENT_DATA_DIR']; d=pd.read_csv(base+'/acs_pa.csv',dtype={'GEOID':str}); d=d[d.GEOID.str.startswith('42027')].copy(); d['rate']=d.below_poverty_est/d.poverty_universe_est.where(d.poverty_universe_est>0)
g=gpd.read_file(base+'/tracts_pa.gpkg'); g['GEOID']=g.GEOID.astype(str)
for denom_min in [1,100]:
 sub=d[d.poverty_universe_est>=denom_min].merge(g,on='GEOID',validate='one_to_one').sort_values('GEOID').reset_index(drop=True)
 print('subset',denom_min,len(sub),sub[sub.poverty_universe_est<100][['GEOID','poverty_universe_est','rate']].to_dict('records'))
 for lab,cls in [('Q',Queen),('R',Rook)]:
  w=cls.from_dataframe(sub,ids='GEOID'); w.transform='r'; W=w.sparse.tocsr(); y=sub.rate.to_numpy(); z=y-y.mean(); den=z@z; n=len(y); s0=W.sum(); I=(n/s0)*(z@(W@z))/den
  rng=np.random.default_rng(20250308); P=49999; idx=np.argsort(rng.random((P,n)),axis=1); zp=y[idx]-y.mean(); Is=(n/s0)*np.einsum('ij,ij->i',zp,(W@zp.T).T)/den; p=(1+sum(Is>=I-1e-14))/(P+1)
  print(lab,round(I,6),p,'neighbors',min(w.cardinalities.values()),'islands',w.islands)
