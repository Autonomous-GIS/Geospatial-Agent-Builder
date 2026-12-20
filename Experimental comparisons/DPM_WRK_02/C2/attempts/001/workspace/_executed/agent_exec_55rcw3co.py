import geopandas as gpd, pandas as pd, numpy as np, os, pyogrio, pyproj, shapely
from shapely.ops import unary_union
w=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
t=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='tracts',engine='pyogrio')
g=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio')
c=pd.read_csv(w+'/tract_road_inventory.csv',dtype={'GEOID':str})
# Reconcile summary and layer totals
classcols=[x for x in c.columns if x.startswith('length_km_')]
print('csv rows/unique GEOID',len(c),c.GEOID.nunique(),'geoid string lengths',c.GEOID.str.len().value_counts().to_dict(),'leading zero',c.GEOID.iloc[0])
print('GPKG rows/geoid',len(g),g.GEOID.nunique(),'tracts',len(t),'crs',g.crs,t.crs,'bounds',g.total_bounds)
print('csv total vs layer length km',c.mapped_road_length_km.sum(),g.length_m.sum()/1000,'class sum',c[classcols].sum().sum())
print('counts reconcile',int(c.mapped_road_feature_tract_count.sum()),len(g),'all tracts road',bool((c.mapped_road_feature_tract_count>0).all()))
print('unique IDs range',c.unique_linearid_count.min(),c.unique_linearid_count.max(),'class cols',classcols)
print('geometry types/valid',g.geom_type.value_counts().to_dict(),g.geometry.is_valid.all(),g.geometry.is_empty.sum(),g.geometry.isna().sum())
print('versions gdal/proj',pyogrio.__gdal_version_string__,pyproj.__version__,pyproj.proj_version_str)
# coverage gaps: any roads outside tracts? limited by clipped result; examine tract overlap via sjoin candidates, area only positive pairs
sj=gpd.sjoin(t[['GEOID','geometry']],t[['GEOID','geometry']],how='inner',predicate='intersects',lsuffix='a',rsuffix='b')
# identify right GEOID column name
cols=[x for x in sj.columns if x.startswith('GEOID')]
print('self spatial join pairs',len(sj),'cols',cols)
# resolve pair indices; for each unique pair compute intersection area
pairs=[]
for li,ri in zip(sj.index.to_numpy(),sj['index_right'].to_numpy()):
 if li<ri:
  a=t.geometry.iloc[li].intersection(t.geometry.iloc[ri]).area
  if a>0: pairs.append((li,ri,a))
print('tract interior overlaps',len(pairs),'max overlap area m2',max([x[2] for x in pairs],default=0))
print('source row unique records in output',g.SRC_ROWID.nunique(),'source ids duplicate counts among output',g.LINEARID.duplicated().sum(),'exact duplicate geometries in output',g.geometry.duplicated().sum())
