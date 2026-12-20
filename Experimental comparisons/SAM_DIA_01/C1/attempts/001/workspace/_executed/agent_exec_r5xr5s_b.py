import geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for f in ['roads_pa.gpkg','tracts_pa.gpkg','counties.geojson']:
 p=os.path.join(D,f)
 print('\n',f, os.path.getsize(p))
 if f.endswith('gpkg'):
  import fiona
  print(fiona.listlayers(p))
  for lyr in fiona.listlayers(p):
   x=gpd.read_file(p,layer=lyr,rows=3)
   print(lyr, x.crs, x.shape, list(x.columns),x.head(2).to_string())
 else:
  x=gpd.read_file(p,rows=3);print(x.crs,list(x.columns),x.head(2).to_string())