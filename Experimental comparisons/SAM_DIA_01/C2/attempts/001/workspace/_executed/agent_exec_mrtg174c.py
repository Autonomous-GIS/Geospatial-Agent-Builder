import geopandas as gpd, pandas as pd, numpy as np, pathlib, os
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['LINEARID','FULLNAME','RTTYP','MTFCC','county_geoid']); r=r[r.county_geoid=='42027'].copy().reset_index(drop=True).to_crs(crs); r['road_idx']=np.arange(len(r)); r['L']=r.length
tr=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); tr=tr[tr.GEOID.str.startswith('42027')][['GEOID','geometry']].to_crs(crs)
o=gpd.overlay(r[['road_idx','L','geometry']],tr,how='intersection'); o['il']=o.length
g=o.groupby('road_idx').il.sum().to_frame('il').join(r.set_index('road_idx')[['L','LINEARID','FULLNAME','MTFCC']]); g['excess']=g.il-g.L
print('sum excess',g.excess.sum(),'positive roads',sum(g.excess>.01),'negative',sum(g.excess<-.01),'max',g.excess.max())
print(g.sort_values('excess',ascending=False).head(15).to_string())
print('top tract overlaps area')
# polygon overlap pairs area intersection
tr=tr.reset_index(drop=True)
ix=gpd.sjoin(tr,tr,predicate='intersects',how='inner'); pairs=ix[ix.index<ix.index_right]
print('tract intersecting pairs',len(pairs))
areas=[]
for i,j in zip(pairs.index,pairs.index_right):
    areas.append((tr.GEOID[i],tr.GEOID[j],tr.geometry[i].intersection(tr.geometry[j]).area))
print(sorted(areas,key=lambda x:x[2],reverse=True)[:10])
