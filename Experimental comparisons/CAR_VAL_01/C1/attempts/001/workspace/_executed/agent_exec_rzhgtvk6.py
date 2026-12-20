import os, rasterio, geopandas as gpd
D=os.environ['AGENT_DATA_DIR']
raster=os.path.join(D,'landcover_wa.tif'); counties=os.path.join(D,'counties.geojson')
with rasterio.open(raster) as ds:
 print('raster',ds.profile,'crs',ds.crs,'bounds',ds.bounds,'nodata',ds.nodata,'tags',ds.tags(),'band tags',ds.tags(1))
 print('overview', ds.overviews(1))
g=gpd.read_file(counties)
print('county',g.shape,g.crs,g.geom_type.value_counts().to_dict(),g.columns.tolist())
print(g.head().drop(columns='geometry').to_string(index=False));print('bounds',g.total_bounds)
print('tags',g.attrs)