import os, pathlib, geopandas as gpd, pandas as pd, json
D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
for f in ['counties.geojson','roads_wa.gpkg']:
 p=D/f
 if f.endswith('gpkg'):
  import fiona
  print(f,'layers',fiona.listlayers(p))
  for layer in fiona.listlayers(p):
   with fiona.open(p,layer=layer) as src:
    print(layer,'crs',src.crs,'schema',src.schema,'features',len(src))
    print('sample properties',list(next(iter(src))['properties'].items())[:20])
    break
 else:
  g=gpd.read_file(p)
  print(f,'rows',len(g),'crs',g.crs,'cols',g.columns.tolist(),'types',g.dtypes.astype(str).to_dict())
  print(g.drop(columns='geometry').head(3).to_string(index=False))
  print(g.total_bounds)
p=D/'county_population.csv'
df=pd.read_csv(p)
print('population rows',len(df),'columns',df.columns.tolist(),'dtypes',df.dtypes.astype(str).to_dict())
print(df.head(8).to_string(index=False)); print(df.tail(3).to_string(index=False))