import geopandas as gpd, numpy as np, os
r=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); k=r[r.county_geoid=='53033'].copy(); cp=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/counties.geojson'); cp=cp[cp.GEOID=='53033'].to_crs(2926).geometry.iloc[0]; kp=k.to_crs(2926)
vals=[]
for i,g in enumerate(kp.geometry):
 l=g.length; inter=g.intersection(cp).length if g.intersects(cp) else 0
 vals.append((l,max(0,l-inter)/l if l else 1, g.distance(cp)))
a=np.array(vals)
for th in [0,.01,.05,.1,.5,.99]: print('outside >',th,(a[:,1]>th).sum())
print('disjoint lengths',np.quantile(a[a[:,2]>0,0],[0,.25,.5,.75,.9,.99,1]),'distance quantiles',np.quantile(a[:,2],[.5,.9,.99,.999,1]))
ix=np.where((a[:,1]>.5)&(a[:,0]>100))[0][:10]
print(k.iloc[ix][['LINEARID','FULLNAME','MTFCC']].to_string(index=False), 'outside frac',a[ix,1], 'len',a[ix,0])
