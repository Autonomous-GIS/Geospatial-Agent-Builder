import os, pandas as pd, geopandas as gpd
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
csv=base/'acs_wa.csv'; gp=base/'tracts_wa.gpkg'
df=pd.read_csv(csv,dtype='string')
print('csv shape',df.shape,'cols',df.columns.tolist())
print(df.head(5).to_string(index=False))
print('\nGPKG layers',gpd.list_layers(gp).to_dict('records'))
g=gpd.read_file(gp,rows=5)
print('geo cols',g.columns.tolist(),'crs',g.crs, 'sample\n',g.drop(columns='geometry').head().to_string(index=False))
