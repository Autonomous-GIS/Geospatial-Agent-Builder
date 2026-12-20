import os, pandas as pd, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
csv=root/'acs_pa.csv'; gp=root/'tracts_pa.gpkg'
df=pd.read_csv(csv,nrows=5); print(df.to_string()); print('\ncolumns',pd.read_csv(csv,nrows=0).columns.tolist())
print('gpd',gpd.__version__)
import fiona
print('layers',fiona.listlayers(gp))
for layer in fiona.listlayers(gp):
 g=gpd.read_file(gp,layer=layer,rows=3); print(layer,g.shape,g.crs,g.columns.tolist()); print(g.drop(columns='geometry').to_string(index=False))
