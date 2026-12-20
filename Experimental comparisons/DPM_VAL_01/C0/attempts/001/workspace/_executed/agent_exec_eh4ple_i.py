import geopandas as gpd,os,numpy as np,pandas as pd
D=os.environ['AGENT_DATA_DIR']; g=gpd.read_file(os.path.join(D,'tracts_fl.gpkg'))
p=g.sindex.query(g.geometry,predicate='intersects'); ix,jx=p; keep=ix<jx; ix=ix[keep]; jx=jx[keep]
gp=g.to_crs(3086)
ov=[]; areas=[]
for i,j in zip(ix,jx):
 ar=gp.geometry.iloc[i].intersection(gp.geometry.iloc[j]).area
 if ar>1: ov.append((i,j,ar))
print('candidate unique pairs',len(ix),'overlap>1sqm',len(ov),'max sqm',max([v[2] for v in ov],default=0)); print('large',[(g.GEOID.iloc[i],g.GEOID.iloc[j],round(ar,1)) for i,j,ar in ov if ar>100])
# area ratios total area geometry vs aland+water
areas=gp.geometry.area; known=g.ALAND+g.AWATER
ratio=areas/known.replace(0,np.nan)
print('area ratio quantiles',ratio.quantile([0,.01,.5,.99,1]).to_dict(),'missing/zero known',int((known==0).sum()))
