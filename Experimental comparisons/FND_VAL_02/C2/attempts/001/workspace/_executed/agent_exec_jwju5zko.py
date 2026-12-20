import os, geopandas as gpd, pandas as pd, numpy as np, shapely, time
from shapely import STRtree
root=os.environ['AGENT_DATA_DIR']
r=gpd.read_file(os.path.join(root,'roads_wa.gpkg'),layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','state_code','county_geoid'])
c=gpd.read_file(os.path.join(root,'counties.geojson'),where="STATEFP = '53'")
source_index=r.index.to_numpy()
mask=r.county_geoid.eq('53033').to_numpy()
king=r.loc[mask].copy()
metric='EPSG:32610'
rg=king.to_crs(metric).geometry.to_numpy()
c=c.to_crs(metric).reset_index(drop=True)
cg=c.geometry.to_numpy(); tree=STRtree(cg)
print('prepared',len(rg),'line length range m',float(shapely.length(rg).min()),float(shapely.length(rg).max()))
t0=time.time(); pairs=tree.query(rg,predicate='intersects'); print('pairs',pairs.shape, 'time',time.time()-t0)
li,ci=pairs
inter=shapely.intersection(rg[li],cg[ci]); lens=shapely.length(inter)
print('positive pairs',int((lens>0.01).sum()),'inter time',time.time()-t0)
# aggregate county lengths for each line/county pair into matrix
n=len(rg); nc=len(c)
L=np.zeros((n,nc),dtype=float)
np.add.at(L,(li,ci),lens)
lengths=shapely.length(rg)
union=shapely.union_all(cg)
covered=shapely.length(shapely.intersection(rg,union))
king_col=int(np.where(c.GEOID.to_numpy()=='53033')[0][0])
kl=L[:,king_col]
order=np.argsort(L,axis=1)
maxci=order[:,-1]; maxlen=L[np.arange(n),maxci]
secondlen=L[np.arange(n),order[:,-2]]
others=L.copy(); others[:,king_col]=0
other_sum=others.sum(axis=1); other_max=others.max(axis=1)
print('covered fractions',np.quantile(covered/lengths,[0,.01,.5,.99,1]))
print('king pct',np.quantile(kl/lengths,[0,.01,.1,.5,.9,.99,1]))
print('other max pct',np.quantile(other_max/lengths,[0,.5,.9,.99,1]))
print('pair_sum over line',np.quantile(L.sum(axis=1)/lengths,[0,.5,.9,.99,1]), 'rows any over',int((L.sum(axis=1)>lengths+0.1).sum()))
print('primary nonKing',int((maxci!=king_col).sum()),'noKing overlap',int((kl<0.1).sum()),'zero covered',int((covered<0.1).sum()))
print('top geography assignments',pd.Series(c.GEOID.to_numpy()[maxci]).value_counts().head(10).to_dict())
print('time',time.time()-t0)