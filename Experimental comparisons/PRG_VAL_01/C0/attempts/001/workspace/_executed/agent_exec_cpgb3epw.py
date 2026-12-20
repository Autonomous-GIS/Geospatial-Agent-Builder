import os, pandas as pd, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
csv=os.path.join(D,'acs_pa.csv'); gpkg=os.path.join(D,'tracts_pa.gpkg')
df=pd.read_csv(csv,nrows=5); print('csv cols',list(df.columns)); print(df.to_string(index=False)); print('csv size',os.path.getsize(csv))
g=gpd.read_file(gpkg, rows=5); print('layers',gpd.list_layers(gpkg)); print('tract cols',list(g.columns)); print(g.head().to_string()); print('crs',g.crs,'gpkg size',os.path.getsize(gpkg))