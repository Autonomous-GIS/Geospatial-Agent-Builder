import geopandas as gpd, pandas as pd, os, pathlib, numpy as np
r=pathlib.Path(os.environ['AGENT_DATA_DIR']); x=gpd.read_file(r/'roads_wa.gpkg');x=x[x.county_geoid.isin(['53033','53053'])].copy();
x['wk']=x.geometry.apply(lambda g:g.wkb); groups=x.groupby('wk'); du=groups.filter(lambda g:len(g)>1);print('dup rows',len(du),'groups',du.wk.nunique(),'total km duplicate rows',du.to_crs(5070).geometry.length.sum()/1000)
for k,g in list(groups):
 if len(g)>1:
  print('n',len(g),'counties',g.county_geoid.tolist(),'ids',g.LINEARID.tolist(),'name',g.FULLNAME.tolist(),'len km',g.to_crs(5070).geometry.length.iloc[0]/1000)
  if len(groups.filter(lambda z:len(z)>1))>0: pass
  if len(g)>1 and sum(1 for _ in []):break
