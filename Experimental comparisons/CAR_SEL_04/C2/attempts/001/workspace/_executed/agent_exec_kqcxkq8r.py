import geopandas as gpd, pandas as pd, os, pathlib
p=pathlib.Path(os.environ['AGENT_DATA_DIR'])
roads=gpd.read_file(p/'roads_pa.gpkg',layer='roads',where="county_geoid='42027'")
print('rows',len(roads),'crs',roads.crs,'bounds',roads.total_bounds)
for col in ['RTTYP','MTFCC','state_code','county_geoid']:
 print(col, roads[col].value_counts(dropna=False).head(30).to_dict())
print('geometry',roads.geom_type.value_counts().to_dict(),'null',roads.geometry.isna().sum(),'empty',roads.geometry.is_empty.sum(),'invalid',(~roads.geometry.is_valid).sum())
print(roads.head(8).drop(columns='geometry').to_string(index=False))
