import os
print(os.popen('python -c "import geopandas,shapely; print(geopandas.__version__, shapely.__version__)"').read())