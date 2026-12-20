import geopandas as gpd, pandas as pd, numpy as np, os
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
r=gpd.read_file(root/'roads_pa.gpkg',layer='roads'); c=gpd.read_file(root/'counties.geojson'); t=c.loc[c.GEOID.eq('42027')].to_crs('EPSG:26918').geometry.iloc[0]
ix=r.sindex.query(c.loc[c.GEOID.eq('42027')].geometry.iloc[0],predicate='intersects')
# project candidate geometry and county; calculate exact intersection lengths
cand=r.iloc[ix].copy().to_crs('EPSG:26918')
ints=cand.geometry.intersection(t)
clen=ints.length
attr=cand.county_geoid.eq('42027').to_numpy()
sp=np.ones(len(cand),dtype=bool)
print('candidate rows',len(cand),'project bounds',cand.total_bounds,'county bounds',t.bounds)
print('length min/max',float(clen.min()),float(clen.max()),'zero',int((clen==0).sum()),'positive',int((clen>0).sum()))
print('attr among intersect',int(attr.sum()),'attr-only (should identify)',int(attr.sum()-(attr & (clen>=0)).sum()))
print('clip length totals all mapped',clen.sum()/1000,'for attr-code subset intersection',clen[attr].sum()/1000)
print('full length km mapped',cand.geometry.length.sum()/1000,'code selected full km total',r[r.county_geoid.eq('42027')].to_crs('EPSG:26918').geometry.length.sum()/1000)
# classify positive length code/group status from whole candidate array; candidate = mapped only
print('clipped length positive rows attr code',int(((clen>0)&attr).sum()),'other code',int(((clen>0)&~attr).sum()),'mapped touch zero attr',int(((clen==0)&attr).sum()),'mapped touch zero other',int(((clen==0)&~attr).sum()))
print('within mapped geometry valid',bool(ints.is_valid.all()), 'geometry types',ints.geom_type.value_counts().to_dict())
