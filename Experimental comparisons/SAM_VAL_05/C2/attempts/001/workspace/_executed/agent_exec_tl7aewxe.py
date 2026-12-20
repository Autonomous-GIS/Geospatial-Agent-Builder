import rasterio, geopandas as gpd, os, json
base=os.environ['AGENT_DATA_DIR']
r=rasterio.open(base+'/landcover_az.tif')
print('raster',r.crs,r.shape,r.bounds,r.dtypes,r.nodata,r.res)
print('tags',r.tags())
print('bandtags',r.tags(1))
print('cmap',r.colormap(1) if r.count==1 else '')
g=gpd.read_file(base+'/tracts_az.gpkg')
print('gdf',len(g),g.crs,g.columns.tolist())
print(g.dtypes.astype(str).to_dict())
print(g.head(3).drop(columns='geometry').to_string(index=False))
print(g.total_bounds)
