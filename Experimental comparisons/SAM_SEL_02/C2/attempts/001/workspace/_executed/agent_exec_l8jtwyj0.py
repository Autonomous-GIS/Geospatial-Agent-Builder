import geopandas as gpd, pandas as pd, os, json
from pathlib import Path
base=Path(os.environ['AGENT_DATA_DIR'])
for f in ['tracts_pa.gpkg','roads_pa.gpkg']:
 print('\n',f)
 print(gpd.list_layers(base/f))
 g=gpd.read_file(base/f, rows=3)
 print(g.crs, g.shape, g.dtypes.astype(str).to_dict())
 print(g.drop(columns='geometry').head().to_dict('records'))
 print('geom',g.geometry.geom_type.value_counts().to_dict())
print('\nACS')
df=pd.read_csv(base/'acs_pa.csv')
print(df.shape,df.columns.tolist(),df.head().to_string(index=False))