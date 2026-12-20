import shapely, geopandas as gpd, pandas as pd, scipy
print(shapely.__version__,gpd.__version__,scipy.__version__)
print(hasattr(shapely,'minimum_bounding_circle'))