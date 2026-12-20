import os
from pathlib import Path
import rasterio, geopandas as gpd, numpy as np
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'analysis_audit.md'
s=f.read_text()
s=s.replace('Generated with Python {platform.python_version()}, Rasterio {rasterio.__version__}, GeoPandas {gpd.__version__}, NumPy {np.__version__}. Output: `elevation_by_cover.csv`.',f'Generated with Python {__import__("platform").python_version()}, Rasterio {rasterio.__version__}, GeoPandas {gpd.__version__}, NumPy {np.__version__}. Output: `elevation_by_cover.csv`.')
f.write_text(s)
assert '{platform.' not in s and '{rasterio.' not in s
print(s[-400:])