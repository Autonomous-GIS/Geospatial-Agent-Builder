import geopandas as gpd,pandas as pd,numpy as np,os,shapely,itertools,collections
b=os.environ['AGENT_DATA_DIR']; t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True)
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True); r['src_id']=np.arange(len(r))
p=gpd.sjoin(r[['src_id','geometry']],t[['GEOID','geometry']],predicate='intersects')
line_geoms=r.geometry.to_numpy()[p.index.to_numpy()]; tract_geoms=t.geometry.to_numpy()[p.index_right.to_numpy()]
p=p.copy(); p['ovgeom']=shapely.intersection(line_geoms,tract_geoms); p['raw_m']=shapely.length(p.ovgeom.to_numpy())
p=p[p.raw_m>1e-7].copy()
# Equal-split coincident line portions between tract polygons. Pairwise intersections are only shared boundaries.
alloc=[]; raw_total=p.raw_m.sum(); shared_total=0.; nshared=0; max_tr_per=0
for fid,g in p.groupby('src_id',sort=False):
 g=g.sort_values('GEOID'); records=list(g[['GEOID','ovgeom','raw_m']].itertuples(index=False,name=None)); sh=np.zeros(len(records))
 for i in range(len(records)):
  for j in range(i+1,len(records)):
   s=records[i][1].intersection(records[j][1]).length
   if s>1e-7: sh[i]+=s; sh[j]+=s; shared_total+=s; nshared+=1
 max_tr_per=max(max_tr_per,len(records))
 for i,(geoid,geom,lraw) in enumerate(records):
  if sh[i]>lraw+1e-5: print('ERROR overshare',fid,geoid,lraw,sh[i]); raise SystemExit
  alloc.append((fid,geoid,lraw-sh[i]/2))
a=pd.DataFrame(alloc,columns=['src_id','GEOID','alloc_m'])
clip=shapely.length(shapely.intersection(r.geometry.to_numpy(),t.geometry.union_all()))
print('raw km',raw_total/1000,'shared km',shared_total/1000,'allocated km',a.alloc_m.sum()/1000,'clip km',clip.sum()/1000,'difference m',a.alloc_m.sum()-clip.sum(),'pairshared',nshared,'multitract max',max_tr_per)
print('features split shared',a.groupby('src_id').alloc_m.count().size, a.groupby('src_id').apply(lambda z:z.alloc_m.count()).value_counts().head().to_dict())
