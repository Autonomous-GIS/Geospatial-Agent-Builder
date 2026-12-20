import pandas as pd, numpy as np, geopandas as gpd, os, fiona
from shapely.geometry import shape
roads=gpd.read_file(os.environ['AGENT_DATA_DIR']+'/roads_wa.gpkg'); kg=roads[roads.county_geoid=='53033'].copy()
# normalized wkb
norm=kg.geometry.map(lambda g:g.normalize().wkb)
kg['norm']=norm
counts=kg.groupby('norm').size(); dupkeys=counts[counts>1].index
D=kg[kg.norm.isin(dupkeys)]
print('normalized duplicates rows',len(D),'groups',len(dupkeys),'sizes',counts[counts>1].value_counts().to_dict())
print('attrs variation group distribution')
print(D.groupby('norm').agg(n=('LINEARID','size'),fullname=('FULLNAME','nunique'),rttyp=('RTTYP','nunique'),mtfcc=('MTFCC','nunique')).groupby(['fullname','rttyp','mtfcc']).size().sort_values(ascending=False).head(12).to_dict())
print(D.groupby('norm').first()[['FULLNAME','RTTYP','MTFCC']].head(20).to_string())
# boundary relationship
kgm=kg.to_crs(32610); bnd=gpd.GeoSeries([shape(next(f['geometry'] for f in fiona.open(os.environ['AGENT_DATA_DIR']+'/counties.geojson') if f['properties']['GEOID']=='53033'))],crs=4326).to_crs(32610).iloc[0]
# intersect boundary exact within predicates; outside length computed difference
inter=kgm.geometry.intersects(bnd); outlen=np.array([g.difference(bnd).length for g in kgm.geometry]); inlen=np.array([g.intersection(bnd).length for g in kgm.geometry]);
print('within boundary strict',kgm.geometry.within(bnd).sum(),'intersect',inter.sum(),'cross outside positive', (outlen>0.01).sum(),'outside length total km',outlen.sum()/1000,'inside km',inlen.sum()/1000,'raw total',kgm.length.sum()/1000)
print('target records entirely outside',(~inter).sum(),'partial',((outlen>0.01)&(inlen>0.01)).sum(),'on boundary approximate', ((outlen<=.01)&(inlen>0)).sum())
# nonking geoms intersect boundary (filter bbox then direct)
non=roads[roads.county_geoid!='53033'].copy(); bounds=bnd.bounds
# spatial index query against boundary
idx=non.sindex.query(bnd,predicate='intersects'); near=non.iloc[idx]
print('nonking candidate intersects',len(near),'county IDs',near.county_geoid.value_counts().head().to_dict())
