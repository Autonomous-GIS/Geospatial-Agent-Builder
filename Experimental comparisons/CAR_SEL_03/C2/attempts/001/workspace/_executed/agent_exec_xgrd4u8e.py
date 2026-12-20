import geopandas as gpd,pandas as pd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
g=gpd.read_file(D/'tracts_az.gpkg'); t=pd.read_csv(D/'acs_az.csv',dtype=str)
print('geo shape',g.shape,'crs',g.crs,'cols',list(g.columns))
print(g.head(2).drop(columns='geometry').to_string(index=False))
print('geom validity',g.geometry.is_valid.sum(), 'empty',g.geometry.is_empty.sum(), 'bounds',g.total_bounds)
print('table shape',t.shape,'cols',list(t.columns));print(t.head(5).to_string(index=False));print(t.dtypes)
