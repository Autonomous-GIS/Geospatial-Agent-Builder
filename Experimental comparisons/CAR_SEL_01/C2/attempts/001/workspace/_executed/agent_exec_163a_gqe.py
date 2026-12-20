import os, pandas as pd, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
csv=root/'acs_fl.csv'; gpkg=root/'tracts_fl.gpkg'
df=pd.read_csv(csv,dtype='string',nrows=5)
print('CSV cols:',df.columns.tolist()); print(df.to_string(index=False))
print('\nLayers:',gpd.list_layers(gpkg).to_dict('records'))
g=gpd.read_file(gpkg, rows=5)
print('GPKG columns',g.columns.tolist()); print('CRS',g.crs,'geom types',g.geom_type.value_counts().to_dict()); print(g.drop(columns='geometry').to_string(index=False))