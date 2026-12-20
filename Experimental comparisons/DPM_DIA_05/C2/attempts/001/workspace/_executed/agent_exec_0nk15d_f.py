import geopandas as gpd, pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR']); roads=gpd.read_file(D/'roads_wa.gpkg', layer='roads')
print('rows',len(roads),'crs',roads.crs,'bounds',roads.total_bounds)
for c in roads.columns[:-1]:
 print(c, roads[c].nunique(dropna=False), roads[c].isna().sum(), roads[c].value_counts(dropna=False).head(8).to_dict())
ct=gpd.read_file(D/'counties.geojson'); print(ct[ct.GEOID.astype(str)=='53033'][['GEOID','NAME','geometry']].to_string(index=False))
print(roads[roads.county_geoid=='53033'].shape)
print(roads[roads.county_geoid=='53033'].head(10).drop(columns='geometry').to_string(index=False))