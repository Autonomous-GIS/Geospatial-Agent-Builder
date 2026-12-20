import geopandas as gpd,pandas as pd,os,numpy as np
w=os.environ['AGENT_WORKSPACE']; b=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(w+'/maricopa_roads_by_tract.gpkg',layer='roads_by_tract',engine='pyogrio')
r=gpd.read_file(b+'/roads_az.gpkg',layer='roads',engine='pyogrio')
print('output distinct SRC_ROWID',g.SRC_ROWID.nunique(),'source rows clipped multiple tracts',int((g.groupby('SRC_ROWID').GEOID.nunique()>1).sum()),'max tracts/source',int(g.groupby('SRC_ROWID').GEOID.nunique().max()))
print('duplicate LINEARID distinct source rows',int(g.groupby('LINEARID').SRC_ROWID.nunique().gt(1).sum()),'output duplicate LINEARID rows',int(g.LINEARID.duplicated().sum()))
print('county_geoid != 04013 rows',int((g.county_geoid!='04013').sum()),'distinct source rows',g.loc[g.county_geoid!='04013','SRC_ROWID'].nunique())
# count output lines with non-trivial geometries and summarize source MTFCC / RTTYP nulls
print('MTFCC class totals km', (g.groupby('ROAD_MTFCC').length_m.sum()/1000).round(3).to_dict())
print('RTTYP null output',int(g.RTTYP.isna().sum()),'RTTYP',g.RTTYP.value_counts(dropna=False).to_dict())
print('field schema',g.dtypes.astype(str).to_dict())
print('geometry exact dup count',int(g.geometry.duplicated().sum()))
# leading ID in raw csv
with open(w+'/tract_road_inventory.csv') as f: print('csv first rows:', ''.join([next(f) for _ in range(3)]))
