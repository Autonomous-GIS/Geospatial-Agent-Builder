import os, geopandas as gpd, pandas as pd,numpy as np, shapely
D=os.environ['AGENT_DATA_DIR']; county0=gpd.read_file(os.path.join(D,'counties.geojson'));county0=county0[county0.GEOID.astype(str)=='42027'].to_crs(4326)
t=gpd.read_file(os.path.join(D,'tracts_pa.gpkg'),where="COUNTYFP = '027'");t=t[(t.STATEFP=='42')&(t.COUNTYFP=='027')].to_crs(26918).reset_index(drop=True)
r=gpd.read_file(os.path.join(D,'roads_pa.gpkg'),bbox=tuple(county0.total_bounds));r=r[r.MTFCC.fillna('').str.startswith('S1')].to_crs(26918).reset_index(drop=True)
cu=county0.to_crs(26918).geometry.union_all(); r['geometry']=r.geometry.map(lambda g:g.intersection(cu));r=r[r.geometry.map(lambda g:g is not None and not g.is_empty and g.length>0)].reset_index(drop=True);r['len']=r.length
sidx=t.sindex; geoms=list(t.geometry);pairs=[]
for i,g in enumerate(r.geometry):
 for j in sidx.query(g,predicate='intersects'):
  L=g.intersection(geoms[int(j)]).length
  if L>1e-7:pairs.append((i,int(j),L))
x=pd.DataFrame(pairs,columns=['i','j','L']); sums=x.groupby('i').L.sum().reindex(range(len(r)),fill_value=0)
print('road len',len(r),'county km',r.len.sum()/1000,'roads no tract match',sum(sums==0),'km',r.loc[sums==0,'len'].sum()/1000)
print('overlap excess roads',sum(sums>r.len+0.01),'excess km',(sums-r.len).clip(lower=0).sum()/1000)
print('under roads',sum(sums<r.len-0.01),'under km',(r.len-sums).clip(lower=0).sum()/1000)
u=shapely.union_all(geoms)
print('tract/county symdiff sqkm',u.symmetric_difference(cu).area/1e6,'tract outside county',u.difference(cu).area/1e6,'county uncovered',cu.difference(u).area/1e6)
print('big no match',r.loc[sums==0,['LINEARID','FULLNAME','len']].sort_values('len',ascending=False).head(10).to_string(index=False))