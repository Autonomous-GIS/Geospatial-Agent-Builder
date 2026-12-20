import geopandas as gpd, rasterio, os
p=os.environ['AGENT_DATA_DIR']
g=gpd.read_file(p+'/tracts_az.gpkg')
print(g.shape,g.crs); print(g.columns.tolist()); print(g.head(3).drop(columns='geometry').to_string())
with rasterio.open(p+'/landcover_az.tif') as ds:
 print(ds.crs,ds.bounds,ds.width,ds.height,ds.res,ds.nodata,ds.dtypes)
 print(ds.tags())
 print(ds.colormap(1) if ds.count else '')