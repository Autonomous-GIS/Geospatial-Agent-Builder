import os, json
from pathlib import Path
import geopandas as gpd, pandas as pd
p=Path(os.environ['AGENT_DATA_DIR'])
print('geojson')
g=gpd.read_file(p/'counties.geojson')
print(g.shape,g.crs, g.columns.tolist(), g.dtypes.astype(str).to_dict())
print(g.head(3).to_string())
print('\npop')
pop=pd.read_csv(p/'county_population.csv')
print(pop.shape,pop.columns.tolist(),pop.head(8).to_string(index=False))
print('\nroad layers')
import fiona
print(fiona.listlayers(p/'roads_wa.gpkg'))
for ly in fiona.listlayers(p/'roads_wa.gpkg'):
 with fiona.open(p/'roads_wa.gpkg',layer=ly) as src:
  print(ly, len(src),src.crs,src.schema)
  print(next(iter(src))['properties'])
