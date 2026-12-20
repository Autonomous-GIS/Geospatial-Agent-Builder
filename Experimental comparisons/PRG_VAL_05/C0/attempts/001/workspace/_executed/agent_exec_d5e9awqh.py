import geopandas as gpd, os, pandas as pd, numpy as np, shapely
from pyproj import Geod
D=os.environ['AGENT_DATA_DIR']; r=gpd.read_file(os.path.join(D,'roads_wa.gpkg')); c=gpd.read_file(os.path.join(D,'counties.geojson')); c=c[c.STATEFP=='53'].reset_index(drop=True)
g=np.array(r.geometry.array); p=np.array(c.geometry.array); geod=Geod(ellps='WGS84')
pairs=shapely.STRtree(p).query(g,predicate='intersects'); ix=shapely.intersection(g[pairs[0]],p[pairs[1]])
l=np.array([geod.geometry_length(x) for x in ix]); full=np.array([geod.geometry_length(x) for x in g]);
perroad=np.bincount(pairs[0],weights=l,minlength=len(r));
print('road not fully covered >1m',np.sum(full-perroad>1),'length diff km',np.sum(full-perroad)/1000, 'negative overlaps km',np.sum(np.maximum(0,perroad-full))/1000)
print('quantiles uncovered m',np.percentile(full-perroad,[0,50,90,99,99.9,100]))
# records crossing > one county with positive lengths
unique_counts=np.bincount(pairs[0][l>0],minlength=len(r))
print('multi county roads',np.sum(unique_counts>1),'overlap assigned geo mismatch')
assignedidx={x:i for i,x in enumerate(c.GEOID)}
wrong=np.array([c.GEOID.iloc[j] != r.county_geoid.iloc[i] for i,j in zip(pairs[0],pairs[1])])
print('pair mismatch',wrong.sum(),'length km',l[wrong].sum()/1000)
# sample largest uncovered
ix_un=np.argsort(full-perroad)[-10:][::-1]
for i in ix_un[:8]: print(i,r.loc[i,['LINEARID','FULLNAME','county_geoid']].to_dict(),full[i],perroad[i],g[i].bounds)
