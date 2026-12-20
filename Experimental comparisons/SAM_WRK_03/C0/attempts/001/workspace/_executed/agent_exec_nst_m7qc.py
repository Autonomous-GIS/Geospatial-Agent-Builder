import os,pandas as pd,geopandas as gpd, numpy as np
r=os.environ['AGENT_DATA_DIR']; a=pd.read_csv(r+'/acs_pa.csv',dtype={'GEOID':str}); a['state']=a.state.astype(int);a['county']=a.county.astype(int); x=a[(a.state==42)&(a.county==27)].copy(); x['poverty_rate']=x.below_poverty_est/x.poverty_universe_est; t=x.poverty_rate.quantile(.75);print('q75',repr(t),'n',sum(x.poverty_rate>=t));
g=gpd.read_file(r+'/tracts_pa.gpkg'); z=x.merge(g[['GEOID','geometry']],on='GEOID',how='left'); print('geo missing',z.geometry.isna().sum(),'dup',g.GEOID.duplicated().sum());
z=gpd.GeoDataFrame(z,geometry='geometry',crs=g.crs).to_crs(5070); hi=z[z.poverty_rate>=t].copy();print('high',len(hi));
# edges positive boundary overlap > .01m
adj={i:set() for i in hi.index}
for i in hi.index:
 for j in hi.index:
  if j<=i: continue
  geom1,geom2=hi.loc[i,'geometry'],hi.loc[j,'geometry']
  if geom1.boundary.intersection(geom2.boundary).length > 0.01:
   adj[i].add(j);adj[j].add(i)
comps=[]; unseen=set(hi.index)
while unseen:
 s=unseen.pop(); stack=[s]; comp={s}
 while stack:
  v=stack.pop()
  for u in adj[v]&unseen: unseen.remove(u);comp.add(u);stack.append(u)
 comps.append(comp)
for c in sorted(comps,key=lambda c:-hi.loc[list(c),'total_population_est'].sum()):
 h=hi.loc[list(c)]; print('group',len(h),'pop',h.total_population_est.sum(),'poor',h.below_poverty_est.sum(),'ids',','.join(h.GEOID.sort_values()))
print('rows',len(hi));