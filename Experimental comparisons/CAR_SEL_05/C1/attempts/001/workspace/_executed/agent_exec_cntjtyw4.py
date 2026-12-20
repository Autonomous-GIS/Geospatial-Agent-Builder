import geopandas as gpd, pandas as pd, pathlib, os
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for fn in ['counties.geojson','roads_az.gpkg']:
 p=D/fn
 try:
  x=gpd.read_file(p, rows=5)
  print('\n',fn,'crs',x.crs,'columns',list(x.columns),'rows sample',len(x))
  print(x.drop(columns='geometry').head().to_string(index=False))
  print('geom',x.geometry.geom_type.value_counts().to_dict())
 except Exception as e: print(type(e),e)
pd_=pd.read_csv(D/'county_population.csv')
print('\npop columns',pd_.columns.tolist(), 'rows',len(pd_)); print(pd_.head(10).to_string(index=False)); print(pd_.tail(3).to_string(index=False))