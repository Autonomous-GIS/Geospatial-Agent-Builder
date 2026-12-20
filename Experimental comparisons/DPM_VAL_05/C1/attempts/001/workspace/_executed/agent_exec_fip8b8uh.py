import os, pandas as pd, geopandas as gpd, json
from pathlib import Path
p=Path(os.environ['AGENT_DATA_DIR'])
acs=pd.read_csv(p/'acs_tx.csv',dtype=str)
print('acs shape',acs.shape,'cols',list(acs.columns)); print(acs.head(4).to_string(index=False)); print(acs.dtypes)
print('geojson')
c=json.load(open(p/'counties.geojson')); print(c.keys(),len(c['features'])); print(c['features'][0]['properties'])
g=gpd.read_file(p/'tracts_tx.gpkg'); print('tracts',g.shape,'crs',g.crs,'cols',g.columns.tolist()); print(g.head(2).drop(columns='geometry').to_string(index=False)); print(g.geom_type.value_counts().to_dict())