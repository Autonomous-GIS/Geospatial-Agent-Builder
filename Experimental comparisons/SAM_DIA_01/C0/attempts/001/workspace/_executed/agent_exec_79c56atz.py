import geopandas as gpd, pandas as pd, numpy as np, os, shapely, json, math
from collections import defaultdict
b=os.environ['AGENT_DATA_DIR']; ws=os.environ['AGENT_WORKSPACE']
t=gpd.read_file(os.path.join(b,'tracts_pa.gpkg'),where="STATEFP='42' AND COUNTYFP='027'").to_crs(26918).sort_values('GEOID').reset_index(drop=True)
r=gpd.read_file(os.path.join(b,'roads_pa.gpkg'),where="county_geoid='42027'").to_crs(26918).reset_index(drop=True)
r['src_id']=np.arange(len(r))
# Candidate line/tract pairs, then measure actual intersection length in projected meters.
pairs=gpd.sjoin(r[['src_id','geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects')
line_geoms=r.geometry.to_numpy()[pairs.index.to_numpy()]
tract_geoms=t.geometry.to_numpy()[pairs['index_right'].to_numpy()]
pairs=pairs.copy(); pairs['overlap_m']=shapely.length(shapely.intersection(line_geoms,tract_geoms))
pairs=pairs[pairs.overlap_m > 1e-7].copy()
# Track all in-study-area length by source feature from summed tract overlaps.
byfeat=pairs.groupby('src_id').overlap_m.sum()
# For midpoint: first clip each feature to union of tract polygons, then take halfway along total clipped length.
union=t.geometry.union_all()
clipped=shapely.intersection(r.geometry.to_numpy(),union)
clip_m=shapely.length(clipped)
print('pair count',len(pairs),'features with overlap',len(byfeat),'sum pair km',pairs.overlap_m.sum()/1000,'clip sum km',clip_m.sum()/1000,'length diff m',pairs.overlap_m.sum()-clip_m.sum())
print('multi parts',sum(g.geom_type=='MultiLineString' for g in clipped),'geom types',pd.Series([g.geom_type for g in clipped]).value_counts().to_dict())
