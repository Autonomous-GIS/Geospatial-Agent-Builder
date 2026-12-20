import geopandas as gpd, pandas as pd, numpy as np, shapely, json, os, math, collections
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg',layer='roads',where="county_geoid = '53033'")
print(roads.shape,roads.crs,roads.head().drop(columns='geometry').to_dict('records'))
counties=gpd.read_file(D/'counties.geojson')
king=counties[counties.GEOID=='53033'].to_crs(roads.crs)
print('king geom',king.geometry.iloc[0].geom_type, king.geometry.iloc[0].is_valid,king.total_bounds)
print('roads bounds',roads.total_bounds)
print('geometry invalid',(~roads.geometry.is_valid).sum(),'empty',roads.geometry.is_empty.sum(),'null',roads.geometry.isna().sum())
print(roads[['RTTYP','MTFCC']].value_counts(dropna=False).head(20))
