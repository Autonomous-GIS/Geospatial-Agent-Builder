import geopandas as gpd, numpy as np, os, fiona
from shapely.geometry import shape
roads=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); target=roads[roads.county_geoid=='53033'].copy(); non=roads[roads.county_geoid!='53033']
with fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') as s: b=shape(next(f['geometry'] for f in s if f['properties']['GEOID']=='53033'))
bm=gpd.GeoSeries([b],crs=4326).to_crs(32610).iloc[0]
ng=non.to_crs(32610); idx=ng.sindex.nearest(bm,return_all=True); print('nearest pair index shape',idx.shape)
dist=[bm.distance(ng.geometry.iloc[i]) for i in idx[1]]; print('nearest nonking distance',min(dist),'ids',non.iloc[idx[1][np.argmin(dist)]].county_geoid)
# distances each target outside entire boundary
km=target.to_crs(32610); outs=km.geometry[~km.geometry.intersects(bm)]; distances=np.array([x.distance(bm) for x in outs]);
print('outside target distances quant',np.quantile(distances,[0,.25,.5,.75,.9,.99,1]))
# stats group duplicate lengths projected using normalize
w=target.geometry.map(lambda x:x.normalize().wkb); c=w.value_counts(); repeated=c[c>1]; lengths=km.length.values
arr=target.assign(norm=w, length=lengths).groupby('norm').agg(n=('LINEARID','size'), length=('length','first'))
print('dup unique geometry group repeated total lengths',arr.loc[arr.n>1,'length'].sum()/1000,'extra duplicate length',((arr.n-1).clip(lower=0)*arr.length).sum()/1000)
# endpoints incidence
from collections import Counter
ends=Counter()
for geom in target.geometry:
 co=list(geom.coords); ends[co[0]]+=1; ends[co[-1]]+=1
freq=np.array(list(ends.values())); print('endpoints unique',len(freq),'incidences',freq.sum(),'degree1/2/3+',[(k,int((freq==k).sum())) for k in [1,2,3]],'>=3',int((freq>=3).sum()),'share endpoint incidences in degree>=2',freq[freq>=2].sum())
