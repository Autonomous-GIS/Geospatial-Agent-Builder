import os,pathlib,geopandas as gpd,pandas as pd,json,networkx as nx,numpy as np
from shapely.geometry import Point
from scipy.spatial import cKDTree
D=pathlib.Path(os.environ['AGENT_DATA_DIR']); W=pathlib.Path(os.environ['AGENT_WORKSPACE'])
# Independent checks on saved artifacts and sensitivity component membership
src=gpd.read_file(D/'tracts_az.gpkg'); ac=pd.read_csv(D/'acs_az.csv'); hos=pd.read_csv(D/'hospitals.csv')
county=src[(src.STATEFP=='04')&(src.COUNTYFP=='021')].copy(); a=ac[(ac.state==4)&(ac.county==21)].copy(); a.GEOID=a.GEOID.astype('int64').astype(str).str.zfill(11);county.GEOID=county.GEOID.astype(str).str.zfill(11); x=county.merge(a,on='GEOID',validate='one_to_one'); x['pr']=x.below_poverty_est/x.poverty_universe_est.replace(0,np.nan)
# sensitivity using stored flags and the actual geometry
z=x.to_crs(26912); pairs=[]
for i in range(len(z)):
 for j in range(i+1,len(z)):
  if z.geometry.iloc[i].touches(z.geometry.iloc[j]):
   shared=z.geometry.iloc[i].boundary.intersection(z.geometry.iloc[j].boundary).length
   pairs.append((i,j,shared))
def comp(q,rook):
 sel=(x.pr>=x.pr.quantile(q)) & (gpd.GeoSeries(x.to_crs(26912).geometry.representative_point(),index=x.index).distance if False else True)
 # independently calculate nearest hospital distances
 h=hos[(hos.state=='AZ')&(hos.status=='OPEN')].copy(); hg=gpd.GeoDataFrame(h,geometry=gpd.points_from_xy(h.longitude,h.latitude),crs=4326).to_crs(26912)
 rp=z.geometry.representative_point(); d=cKDTree(np.c_[hg.geometry.x,hg.geometry.y]).query(np.c_[rp.x,rp.y])[0]/1000
 sel=(x.pr>=x.pr.quantile(q))&(d>=pd.Series(d).quantile(q))
 G=nx.Graph(); ids=np.flatnonzero(sel.to_numpy());G.add_nodes_from(ids)
 for i,j,l in pairs:
  if sel.iloc[i] and sel.iloc[j] and (l>1 if rook else True): G.add_edge(i,j)
 return {tuple(sorted(x.GEOID.iloc[k] for k in c)) for c in nx.connected_components(G)},int(sel.sum())
r75,n75=comp(.75,True);q75,nq=comp(.75,False)
r70,n70=comp(.70,True);r80,n80=comp(.80,True)
g=gpd.read_file(W/'clusters.gpkg'); s=pd.read_csv(W/'cluster_summary.csv')
print('outputs',[(f,(W/f).exists(),(W/f).stat().st_size if (W/f).exists() else None) for f in ['clusters.gpkg','cluster_summary.csv','decision_note.md','analysis.py']])
print('input rows',len(county),len(a),'all matches',x.GEOID.notna().all(),'zero poverty universe',int((x.poverty_universe_est==0).sum()))
print('q75',r75==q75,'rook/queen components',r75,q75)
print('selected comps/sensitivity',n70,len(r70),n75,len(r75),n80,len(r80))
print('geometry output count valid/crs',len(g),g.geometry.is_valid.all(),g.crs,'duplicates',g.GEOID.duplicated().sum())
print('summary rollups',s.n_tracts.sum(),int(s.population_est.sum()),int(s.below_poverty_est.sum()),'sum output pop',int(g.total_population_est.sum()))
note=(W/'decision_note.md').read_text(); print('note words',len(note.split())); print('note content\n',note)
