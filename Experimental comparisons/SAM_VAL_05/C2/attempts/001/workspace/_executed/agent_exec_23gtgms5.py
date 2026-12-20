import rasterio, geopandas as gpd, os, numpy as np, collections
base=os.environ['AGENT_DATA_DIR']; r=rasterio.open(base+'/landcover_az.tif')
a=r.read(1)
print('raster values',np.unique(a,return_counts=True))
g=gpd.read_file(base+'/tracts_az.gpkg')
print('gdf',len(g),g.crs,g.columns.tolist(),g.dtypes.astype(str).to_dict())
print(g.head(3).drop(columns='geometry').to_string(index=False)); print(g.total_bounds)
