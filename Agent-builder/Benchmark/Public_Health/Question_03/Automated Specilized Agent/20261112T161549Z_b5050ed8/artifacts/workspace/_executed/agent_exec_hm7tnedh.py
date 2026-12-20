import pandas as pd, geopandas as gpd, os
from pathlib import Path
D=Path(os.environ['AGENT_DATA_DIR'])
sv=pd.read_csv(D/'svi_nyc_tracts.csv')
print('SVI shape',sv.shape,'columns',sv.columns.tolist())
print(sv.head(4).to_string(index=False))
print('SVI dtypes',sv.dtypes.to_dict())
for fn in ['places_tracts_bronx.gpkg','places_tracts_brooklyn.gpkg','places_tracts_queens.gpkg']:
 g=gpd.read_file(D/fn)
 print('\n',fn,'rows',len(g),'crs',g.crs,'cols',g.columns.tolist())
 print(g.dtypes.to_dict())
 print(g.head(1).drop(columns='geometry').to_dict('records'))
