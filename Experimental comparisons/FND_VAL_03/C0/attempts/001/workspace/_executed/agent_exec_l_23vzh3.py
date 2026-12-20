import importlib.util
for x in ['shapely','pyproj','geopandas']: print(x,importlib.util.find_spec(x))