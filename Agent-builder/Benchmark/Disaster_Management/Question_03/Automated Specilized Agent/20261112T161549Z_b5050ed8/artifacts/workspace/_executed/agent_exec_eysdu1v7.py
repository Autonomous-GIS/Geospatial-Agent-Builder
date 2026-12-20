import os, geopandas as gpd, pandas as pd, numpy as np
from pyproj import datadir
from shapely.ops import unary_union
D=os.environ['AGENT_DATA_DIR']; W=os.environ['AGENT_WORKSPACE']; datadir.set_data_dir('/usr/share/proj')
fo=gpd.read_file(os.path.join(D,'ida_2021_lancaster_footprint.gpkg')).to_crs(26918)
tr=gpd.read_file(os.path.join(D,'lancaster_2020_population_tracts.gpkg')).to_crs(26918)
fu=fo.geometry.union_all(); tu=tr.geometry.union_all()
print('foot uncovered by tracts m2',fu.difference(tu).area, 'coverage%',100*(1-fu.difference(tu).area/fu.area))
print('tract geoms overlap check',sum(tr.geometry.iloc[i].intersection(tr.geometry.iloc[j]).area for i in range(len(tr)) for j in range(i+1,len(tr))))
# nearest school
sc=gpd.read_file(os.path.join(D,'schools_lancaster_2021.gpkg')).to_crs(26918)
d=sc.geometry.distance(fu)
print('nearest school meters',d.min(),sc.iloc[d.argmin()][['NAME','CITY']].to_dict())
q=pd.read_csv(os.path.join(D,'conestoga_gauge_daily_2021.csv'),parse_dates=['date'])
print('daily continuity missing',len(pd.date_range(q.date.min(),q.date.max(),freq='D').difference(q.date)))
print('change sep2 / aug31',13800/317)
print('metric bounds footprint',fo.total_bounds,'tract bounds',tr.total_bounds)
