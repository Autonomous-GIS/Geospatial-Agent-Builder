import pandas as pd, json, geopandas as gpd, os
from pathlib import Path
r=Path(os.environ['AGENT_DATA_DIR'])
pd.set_option('display.max_columns',30)
d=pd.read_csv(r/'acs_fl.csv',dtype='string')
print('CSV shape',d.shape,'columns',list(d.columns)); print(d.head(5).to_string(index=False)); print(d.dtypes.to_string())
g=gpd.read_file(r/'counties.geojson')
print('county rows',len(g),'crs',g.crs,'cols',list(g.columns),'geom',g.geom_type.value_counts().to_dict(),'bounds',g.total_bounds)
print(g.head(3).drop(columns='geometry').to_string(index=False))
with open(r/'counties.geojson') as f: x=json.load(f)
print('geojson keys',x.keys(),'metadata', {k:v for k,v in x.items() if k!='features'})
