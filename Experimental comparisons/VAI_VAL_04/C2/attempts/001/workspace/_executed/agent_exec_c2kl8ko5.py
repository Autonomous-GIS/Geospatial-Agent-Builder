import os, pandas as pd, geopandas as gpd, pathlib
root=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['acs_pa.csv','pm25_daily.csv']:
 d=pd.read_csv(root/f,nrows=5); print('\n',f,d.columns.tolist()); print(d.to_string(index=False))
print('\nLayers',gpd.list_layers(root/'tracts_pa.gpkg'))
g=gpd.read_file(root/'tracts_pa.gpkg',rows=5); print(g.crs,g.columns.tolist()); print(g.drop(columns='geometry').to_string(index=False)); print(g.geometry.geom_type.value_counts())