import geopandas as gpd, pandas as pd, os, json
p=os.environ['AGENT_DATA_DIR']
for fn in ['counties.geojson','roads_wa.gpkg']:
 path=os.path.join(p,fn)
 try:
  g=gpd.read_file(path)
  print(fn, g.shape, g.crs, g.geom_type.value_counts().to_dict(),g.columns.tolist())
  print(g.head(3).drop(columns='geometry').to_dict('records'))
 except Exception as e: print(type(e),e)
pop=pd.read_csv(os.path.join(p,'county_population.csv'));print('population',pop.shape,pop.columns.tolist(),pop.head().to_dict('records'))