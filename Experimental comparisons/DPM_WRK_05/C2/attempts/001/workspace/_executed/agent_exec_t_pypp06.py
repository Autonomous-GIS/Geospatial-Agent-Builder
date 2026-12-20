import geopandas as gpd, pandas as pd, pathlib, json, os, fiona
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
print('gpd',gpd.__version__)
for f in ['counties.geojson','roads_wa.gpkg']:
 p=D/f
 print('\n',f, fiona.listlayers(p) if p.suffix=='.gpkg' else '')
 if f.endswith('gpkg'):
  for layer in fiona.listlayers(p):
   with fiona.open(p,layer=layer) as src: print(layer,src.schema,src.crs,len(src),src.bounds)
 else:
  x=gpd.read_file(p);print(x.shape,x.crs,x.columns.tolist(),x.head(2).drop(columns='geometry').to_dict('records'))
print('\npop')
p=pd.read_csv(D/'county_population.csv');print(p.shape,p.columns.tolist());print(p.head(8).to_string(index=False));print(p.tail(3).to_string(index=False))