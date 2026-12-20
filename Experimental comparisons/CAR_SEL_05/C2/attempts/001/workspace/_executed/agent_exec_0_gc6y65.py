import os, geopandas as gpd, pandas as pd, fiona
b=os.environ['AGENT_DATA_DIR']
print('layers',fiona.listlayers(os.path.join(b,'roads_az.gpkg')))
for ly in fiona.listlayers(os.path.join(b,'roads_az.gpkg')):
 with fiona.open(os.path.join(b,'roads_az.gpkg'),layer=ly) as x:
  print(ly, len(x),x.schema,x.crs)
  for i,feat in enumerate(x):
   if i==2: break
   print(dict(feat['properties']))
c=gpd.read_file(os.path.join(b,'counties.geojson')); print(c.shape,c.crs,c.columns.tolist()); print(c.head(2).to_string())
p=pd.read_csv(os.path.join(b,'county_population.csv')); print(p.shape,p.columns.tolist()); print(p.head().to_string())