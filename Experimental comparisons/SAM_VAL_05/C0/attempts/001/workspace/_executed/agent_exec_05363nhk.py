import geopandas as gpd, rasterio, os
p=os.path.join(os.environ['AGENT_DATA_DIR'],'tracts_az.gpkg')
print(gpd.list_layers(p))
with rasterio.open(os.path.join(os.environ['AGENT_DATA_DIR'],'landcover_az.tif')) as r:
 print(r.count,r.crs,r.bounds,r.res,r.nodata,r.dtypes,r.width,r.height)
 print(r.tags())
 print(r.tags(1))
g=gpd.read_file(p)
print(g.shape,g.crs,g.columns.tolist())
print(g.head(3).to_string())