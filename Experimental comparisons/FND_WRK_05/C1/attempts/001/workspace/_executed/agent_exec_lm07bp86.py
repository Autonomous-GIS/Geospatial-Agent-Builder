import pandas as pd, geopandas as gpd, json, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
for f in ['hospitals.csv','county_population.csv']:
 d=pd.read_csv(D/f, nrows=8); print('\n',f,d.columns.tolist()); print(d.to_string(index=False))
print('\ncounty geo')
g=gpd.read_file(D/'counties.geojson'); print(g.columns.tolist(), g.crs, len(g)); print(g.drop(columns='geometry').head().to_string(index=False))
import fiona
print('\nroad layers',fiona.listlayers(D/'roads_az.gpkg'))
for layer in fiona.listlayers(D/'roads_az.gpkg'):
 with fiona.open(D/'roads_az.gpkg',layer=layer) as src: print(layer,len(src),src.schema,src.crs)
