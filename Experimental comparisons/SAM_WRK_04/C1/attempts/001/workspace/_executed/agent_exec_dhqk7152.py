import rasterio, geopandas as gpd, os
D=os.environ['AGENT_DATA_DIR']
for p in ['roads_pa.gpkg','counties.geojson']:
 f=os.path.join(D,p); print('\n',p)
 if p.endswith('gpkg'):
  import fiona; print(fiona.listlayers(f))
  for l in fiona.listlayers(f):
   x=gpd.read_file(f,layer=l); print(l,x.shape,x.crs,x.geom_type.value_counts().to_dict(),x.columns.tolist(),x.head(2).to_string(index=False))
 else:
  x=gpd.read_file(f);print(x.shape,x.crs,x.columns.tolist(),x.head(2).to_string(index=False))
r=rasterio.open(os.path.join(D,'landcover_pa.tif'));print('\nraster',r.profile, r.bounds, r.nodata)
