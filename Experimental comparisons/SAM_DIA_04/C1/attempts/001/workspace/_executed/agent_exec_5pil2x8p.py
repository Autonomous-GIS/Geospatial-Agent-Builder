import shapely, rasterio, geopandas as gpd
print(shapely.__version__,rasterio.__version__,gpd.__version__,hasattr(shapely,'intersection'),hasattr(shapely,'box'))