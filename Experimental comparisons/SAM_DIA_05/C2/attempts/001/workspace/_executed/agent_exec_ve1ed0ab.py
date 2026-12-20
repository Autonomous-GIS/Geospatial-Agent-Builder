import geopandas as gpd, os, pandas as pd
D=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(D+'/tracts_az.gpkg'); r=gpd.read_file(D+'/roads_az.gpkg')
t=t[(t.STATEFP=='04')&(t.COUNTYFP=='013')].to_crs(26912)
r=r.to_crs(26912); topids=['04013420213','04013422659','04013422624','04013420708','04013093101','04013420707','04013113204','04013113503','04013109001','04013112521']
idx=r.sindex; out=[]
for _,tr in t[t.GEOID.isin(topids)].iterrows():
 ids=idx.query(tr.geometry,predicate='intersects')
 d={}
 for i in ids:
  g=r.geometry.iloc[i].intersection(tr.geometry)
  if g.length>0:d[r.MTFCC.iloc[i]]=d.get(r.MTFCC.iloc[i],0)+g.length/1000
 out.append((tr.GEOID,sorted(d.items(),key=lambda x:-x[1])[:6]))
for i in out:print(i)