import os,pandas as pd,geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_pa.csv')
df['GEOID']=df.GEOID.astype('int64').astype(str).str.zfill(11)
c=df[(df.state==42)&(df.county==27)].copy().sort_values('GEOID').reset_index(drop=True)
c['poverty_rate']=c.below_poverty_est/c.poverty_universe_est
q=c.poverty_rate.quantile(.75)
c['qualifies']=c.poverty_rate>=q
print('n',len(c),'q',q,'qualifying',c.qualifies.sum())
g=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts')
g['GEOID']=g.GEOID.astype(str).str.zfill(11)
joined=c.merge(g[['GEOID','geometry']],on='GEOID',validate='one_to_one')
print('join',len(joined),'crs',g.crs,'valid',g.geometry.is_valid.all())
sel=gpd.GeoDataFrame(joined[joined.qualifies].copy(),geometry='geometry',crs=g.crs).to_crs('EPSG:32618').reset_index(drop=True)
# graph edge if shared boundary length > 0.01m
adj={i:set() for i in range(len(sel))}
for i in range(len(sel)):
 for j in range(i+1,len(sel)):
  if sel.geometry.iloc[i].boundary.intersection(sel.geometry.iloc[j].boundary).length > 0.01:
   adj[i].add(j);adj[j].add(i)
comps=[]; seen=set()
for i in range(len(sel)):
 if i not in seen:
  stack=[i];seen.add(i); comp=[]
  while stack:
   x=stack.pop(); comp.append(x)
   for z in adj[x]:
    if z not in seen: seen.add(z);stack.append(z)
  comps.append(comp)
for ix,comp in enumerate(sorted(comps,key=lambda a:min(sel.GEOID.iloc[a]))):
 z=sel.iloc[comp]
 print(ix+1,'count',len(comp),'pop',z.total_population_est.sum(),'poverty universe',z.poverty_universe_est.sum(),'below',z.below_poverty_est.sum(), 'tracts',z.GEOID.tolist())
 print([(row.GEOID,round(row.poverty_rate,4),int(row.total_population_est)) for row in z.itertuples()])