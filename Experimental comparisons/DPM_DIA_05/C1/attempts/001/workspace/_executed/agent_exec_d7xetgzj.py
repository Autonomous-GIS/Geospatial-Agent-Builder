import shapely, numpy as np, pandas as pd, geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="county_geoid = '53033'")
king=gpd.read_file(D/'counties.geojson'); king=king[king.GEOID=='53033'].to_crs(32610).geometry.iloc[0]
r=roads.to_crs(32610); geoms=np.array(r.geometry.values,dtype=object)
# duplicate geometry groups normalized (orientation-insensitive)
keys=[shapely.to_wkb(shapely.normalize(g)) for g in geoms]
vc=pd.Series(keys).value_counts()
print('distinct IDs',roads.LINEARID.nunique(),'dup id rows',roads.LINEARID.duplicated(keep=False).sum())
print('dup normalized groups', (vc>1).sum(),'rows in repeated groups',vc[vc>1].sum(), 'extra rows',sum(vc[vc>1]-1))
# exact directional bytes
vcd=pd.Series([shapely.to_wkb(g) for g in geoms]).value_counts()
print('exact groups rows extras', (vcd>1).sum(),vcd[vcd>1].sum(),sum(vcd[vcd>1]-1))
lengths=shapely.length(geoms)
print('length m total',lengths.sum(),'quantiles',np.quantile(lengths,[0,.01,.1,.5,.9,.99,1]),'zero',sum(lengths==0))
# boundary comparisons
b=king.boundary
inter=shapely.intersects(geoms,b)
# lengths outside via difference with county boundary polygon
outside=shapely.difference(geoms,king)
outlen=shapely.length(outside)
within=shapely.covers(king,geoms)
print('boundary intersects',inter.sum(),'fully covers',within.sum(),'outside nonzero rows',sum(outlen>0.01),'out meters total',outlen.sum(),'max',outlen.max())
# endpoints distance to county boundary, boundary count near 1m
starts=shapely.get_point(geoms,0); ends=shapely.get_point(geoms,-1)
d1=shapely.distance(starts,b); d2=shapely.distance(ends,b)
print('endpoint within 1m boundary',sum(d1<=1)+sum(d2<=1),'within 10m',sum(d1<=10)+sum(d2<=10),'endpoints')
# endpoint match counts via coordinates exact and pairs within 1m
coords=[]
for i,g in enumerate(geoms):
 coords.extend([(g.coords[0][0],g.coords[0][1],i,0),(g.coords[-1][0],g.coords[-1][1],i,1)])
pts=shapely.points(np.array([x[0] for x in coords]),np.array([x[1] for x in coords]))
tree=shapely.STRtree(pts)
pairs=tree.query(pts,predicate='dwithin',distance=1.0)
# each endpoint has neighbor excluding own feature (same line opposite endpoint accepted only weird)
valid=pairs[0]!=pairs[1]
# count neighbors other endpoint indexes
neighcnt=np.zeros(len(pts),dtype=int)
for a,bb in zip(pairs[0][valid],pairs[1][valid]):
 if coords[a][2]!=coords[bb][2]: neighcnt[a]+=1
print('endpoints exact peer',sum(neighcnt>0),'orphan >1m',sum(neighcnt==0),'near endpoint pairs',valid.sum()//2,'endpoints')
