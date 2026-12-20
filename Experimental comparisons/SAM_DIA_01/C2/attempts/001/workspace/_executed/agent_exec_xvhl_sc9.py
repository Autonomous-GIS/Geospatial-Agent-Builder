import geopandas as gpd, pandas as pd, numpy as np, pathlib, os
from shapely.ops import unary_union
root=pathlib.Path(os.environ['AGENT_DATA_DIR']); crs='EPSG:26918'
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads',columns=['LINEARID','county_geoid']); r=r[r.county_geoid=='42027'].copy().reset_index(drop=True).to_crs(crs); r['road_idx']=np.arange(len(r)); r['L']=r.length
tr=gpd.read_file(root/'tracts_pa.gpkg',layer='tracts'); tr=tr[tr.GEOID.str.startswith('42027')][['GEOID','geometry']].to_crs(crs).sort_values('GEOID')
o=gpd.overlay(r[['road_idx','geometry']],tr,how='intersection'); o=o[o.length>1e-8].copy()
# union each road
u=o.groupby('road_idx').geometry.apply(lambda gs: unary_union(list(gs))).rename('union')
lengths=u.map(lambda g:g.length)
print('union clipped total',lengths.sum()/1000,'source total',r.L.sum()/1000,'delta', (lengths-r.set_index('road_idx').L).describe().to_dict())
# allocate sequential difference per road among tracts
by={}
# manageable group rows
for rid,group in o.sort_values(['road_idx','GEOID']).groupby('road_idx',sort=False):
    prior=None
    for _,row in group.iterrows():
        geom=row.geometry
        unique=geom if prior is None else geom.difference(prior)
        L=unique.length
        if L>1e-8: by[row.GEOID]=by.get(row.GEOID,0)+L
        prior=geom if prior is None else unary_union([prior,geom])
print('sequential total',sum(by.values())/1000,'diff union',sum(by.values())/1000-lengths.sum()/1000)
print('outside tract of source',r.L.sum()/1000-lengths.sum()/1000)
