import os, pathlib, geopandas as gpd, pandas as pd, numpy as np
from libpysal.weights import Queen, Rook
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); d=pd.read_csv(root/'acs_pa.csv'); g=gpd.read_file(root/'tracts_pa.gpkg')
d['GEOID']=d.GEOID.astype(str); g['GEOID']=g.GEOID.astype(str)
c=d[(d.state==42)&(d.county==27)].copy()
c['poverty_rate']=c.below_poverty_est/c.poverty_universe_est
print('missing denominator',c.poverty_universe_est.isna().sum(),'zeros',(c.poverty_universe_est==0).sum(),'missing counts',c[['below_poverty_est','total_population_est']].isna().sum().to_dict())
q=c.poverty_rate.quantile(.75,interpolation='linear'); c['selected']=c.poverty_rate>=q
print('n',len(c),'q',q,'rate percent',q*100,'selected',c.selected.sum())
geo=c[['GEOID']].merge(g[g.GEOID.isin(c.GEOID)],on='GEOID',validate='1:1').set_index('GEOID').loc[c.GEOID].reset_index(drop=True)
# use weights check order generated rows same as c
for Cls in (Queen,Rook):
 w=Cls.from_dataframe(geo); print(Cls.__name__, 'islands',w.islands,'n',w.n)
 ids=list(geo.index[c.selected.to_numpy()]); elig=set(ids); adj={i:set(j for j in w.neighbors[i] if j in elig) for i in ids}; comps=[]
 while elig:
  seed=next(iter(elig)); stack=[seed]; comp=set()
  while stack:
   x=stack.pop()
   if x in comp:continue
   comp.add(x); stack += list(adj[x]-comp)
  comps.append(comp); elig -= comp
 print('comps', sorted([sorted(c.GEOID.iloc[list(x)].tolist()) for x in comps],key=lambda z:(-len(z),z)))
 for x in comps:
  sub=c.iloc[sorted(x)]
  print('  ',len(x),int(sub.total_population_est.sum()),sub.GEOID.tolist(), 'rates',sub.poverty_rate.round(4).tolist())
print(c.loc[c.selected,['GEOID','NAME','poverty_rate','poverty_universe_est','below_poverty_est','total_population_est']].sort_values('GEOID').to_string(index=False))
