import os, pandas as pd, geopandas as gpd
from pathlib import Path
root=Path(os.environ['AGENT_DATA_DIR'])
df=pd.read_csv(root/'acs_tx.csv', nrows=5); print('csv cols',list(df.columns)); print(df.to_string(index=False))
import fiona
print('layers',fiona.listlayers(root/'tracts_tx.gpkg'))
for layer in fiona.listlayers(root/'tracts_tx.gpkg'):
 g=gpd.read_file(root/'tracts_tx.gpkg',layer=layer,rows=5); print(layer, g.crs, g.shape, g.columns.tolist()); print(g.drop(columns='geometry').head().to_string(index=False))